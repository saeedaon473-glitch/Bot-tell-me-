#!/usr/bin/env python3
"""
بوت صارحني — استقبال رسائل مجهولة بأمان تام
نمط التشغيل: Polling | الرد: Native Reply (سحب الرسالة)
"""

import os
import json
import html
import logging
import time
import random
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    BotCommand,
    Message,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    InlineQueryHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode
from telegram.error import BadRequest, Forbidden

# ─────────────────────────────────────────
#  إعدادات
# ─────────────────────────────────────────
BOT_TOKEN: str = ""  # أضف التوكن هنا
ADMIN_ID: int = 0   # أضف ADMIN_ID هنا
BOT_USERNAME: str = ""
BOT_ID: int = 0
CACHE_FILE: Path = Path(__file__).parent / "cache.json"
CHANNEL_USERNAME: str = "vf_5b"

logging.basicConfig(format="%(asctime)s | %(levelname)s | %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────
#  ثوابت
# ─────────────────────────────────────────
HEARTS = ["🩷", "❤️", "💛", "💚", "💙", "💜", "🤍", "🧡", "❤️‍🔥"]

ADHKAR = [
    "سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، سُبْحَانَ اللَّهِ الْعَظِيمِ",
    "اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّد",
    "أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ",
    "لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِير",
    "حَسْبُنَا اللَّهُ وَنِعْمَ الْوَكِيل",
    "لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ",
    "بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ",
    "رَضِيتُ بِاللَّهِ رَبًّا، وَبِالْإِسْلَامِ دِينًا، وَبِمُحَمَّدٍ نَبِيًّا",
    "اللَّهُمَّ أَعِنِّي عَلَى ذِكْرِكَ وَشُكْرِكَ وَحُسْنِ عِبَادَتِك",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْعَفْوَ وَالْعَافِيَة",
    "اللَّهُمَّ اغْفِرْ لِي وَارْحَمْنِي وَاهْدِنِي وَارْزُقْنِي",
    "يَا حَيُّ يَا قَيُّومُ بِرَحْمَتِكَ أَسْتَغِيث",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَن",
    "سُبْحَانَ اللَّهِ، وَالْحَمْدُ لِلَّهِ، وَلَا إِلَهَ إِلَّا اللَّهُ، وَاللَّهُ أَكْبَر",
    "اللَّهُمَّ لَكَ الْحَمْدُ كَمَا يَنْبَغِي لِجَلَالِ وَجْهِكَ وَعَظِيمِ سُلْطَانِك",
    "اللَّهُمَّ آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّار",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْجَنَّةَ وَأَعُوذُ بِكَ مِنَ النَّار",
    "اللَّهُمَّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي",
    "تَوَكَّلْتُ عَلَى اللَّهِ، وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّه",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا وَرِزْقًا طَيِّبًا وَعَمَلًا مُتَقَبَّلًا",
    "أَعُوذُ بِكَلِمَاتِ اللَّهِ التَّامَّاتِ مِنْ شَرِّ مَا خَلَق",
    "اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَهَ إِلَّا أَنْتَ، خَلَقْتَنِي وَأَنَا عَبْدُكَ",
    "اللَّهُمَّ اكْفِنِي بِحَلَالِكَ عَنْ حَرَامِكَ وَأَغْنِنِي بِفَضْلِكَ عَمَّنْ سِوَاك",
    "اللَّهُمَّ إِنِّي ظَلَمْتُ نَفْسِي فَاغْفِرْ لِي، إِنَّهُ لَا يَغْفِرُ الذُّنُوبَ إِلَّا أَنْت",
    "سُبْحَانَكَ اللَّهُمَّ وَبِحَمْدِكَ، أَشْهَدُ أَنْ لَا إِلَهَ إِلَّا أَنْتَ، أَسْتَغْفِرُكَ وَأَتُوبُ إِلَيْك",
    "اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ وَعَلَى آلِ مُحَمَّدٍ كَمَا صَلَّيْتَ عَلَى إِبْرَاهِيمَ",
    "اللَّهُمَّ أَصْلِحْ لِي دِينِي الَّذِي هُوَ عِصْمَةُ أَمْرِي",
    "رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ وَلِلْمُؤْمِنِينَ يَوْمَ يَقُومُ الْحِسَاب",
    "اللَّهُمَّ أَلِّفْ بَيْنَ قُلُوبِنَا وَأَصْلِحْ ذَاتَ بَيْنِنَا",
    "رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا وَهَبْ لَنَا مِن لَّدُنكَ رَحْمَة",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ حُسْنَ الْخَاتِمَة",
    "رَبِّ أَوْزِعْنِي أَنْ أَشْكُرَ نِعْمَتَكَ الَّتِي أَنْعَمْتَ عَلَيَّ",
    "اللَّهُمَّ بِكَ أُصْبِحُ وَبِكَ أُمْسِي وَبِكَ نَحْيَا وَبِكَ نَمُوتُ",
    "حَسْبِيَ اللَّهُ لَا إِلَهَ إِلَّا هُوَ عَلَيْهِ تَوَكَّلْتُ وَهُوَ رَبُّ الْعَرْشِ الْعَظِيم",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الثَّبَاتَ فِي الْأَمْرِ وَالْعَزِيمَةَ عَلَى الرُّشْد",
    "لَا إِلَهَ إِلَّا اللَّهُ الْعَلِيُّ الْعَظِيم، لَا إِلَهَ إِلَّا اللَّهُ الْحَلِيمُ الْكَرِيم",
    "اللَّهُمَّ اهْدِنَا فِيمَنْ هَدَيْتَ وَعَافِنَا فِيمَنْ عَافَيْت",
    "رَبَّنَا تَقَبَّلْ مِنَّا إِنَّكَ أَنْتَ السَّمِيعُ الْعَلِيم",
    "اللَّهُمَّ فَرِّجْ هَمِّي وَاكْشِفْ غَمِّي وَأَجِبْ دَعْوَتِي",
    "اللَّهُمَّ اغْفِرْ لِحَيِّنَا وَمَيِّتِنَا وَشَاهِدِنَا وَغَائِبِنَا",
    "رَبِّ إِنِّي مَسَّنِيَ الضُّرُّ وَأَنْتَ أَرْحَمُ الرَّاحِمِين",
    "اللَّهُمَّ اجْعَلْنِي مِنَ الَّذِينَ إِذَا أَحْسَنُوا اسْتَبْشَرُوا",
    "رَبَّنَا هَبْ لَنَا مِنْ أَزْوَاجِنَا وَذُرِّيَّاتِنَا قُرَّةَ أَعْيُنٍ وَاجْعَلْنَا لِلْمُتَّقِينَ إِمَامًا",
    "اللَّهُمَّ اجْعَلِ الْقُرْآنَ رَبِيعَ قَلْبِي وَنُورَ صَدْرِي",
    "رَبَّنَا آتِنَا مِن لَّدُنكَ رَحْمَةً وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًا",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْكَسَلِ وَالْهَرَمِ وَالْمَغْرَمِ وَالْمَأْثَم",
    "اللَّهُمَّ أَحْسِنْ عَاقِبَتَنَا فِي الْأُمُورِ كُلِّهَا",
    "رَبَّنَا لَا تَجْعَلْنَا مَعَ الْقَوْمِ الظَّالِمِين",
    "اللَّهُمَّ إِنَّكَ عَفُوٌّ تُحِبُّ الْعَفْوَ فَاعْفُ عَنِّي",
    "اللَّهُمَّ اجْعَلْ أَوْسَعَ رِزْقِكَ عَلَيَّ عِنْدَ كِبَرِ سِنِّي وَانْقِطَاعِ عُمُرِي",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْهُدَى وَالتُّقَى وَالْعَفَافَ وَالْغِنَى",
    "رَبِّ زِدْنِي عِلْمًا وَأَلْحِقْنِي بِالصَّالِحِين",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ فِعْلَ الْخَيْرَاتِ وَتَرْكَ الْمُنْكَرَاتِ وَحُبَّ الْمَسَاكِين",
    "اللَّهُمَّ أَصْلِحْ لِي دِينِي وَدُنْيَايَ وَآخِرَتِي",
    "سُبْحَانَ اللَّهِ وَبِحَمْدِهِ عَدَدَ خَلْقِهِ وَرِضَا نَفْسِهِ وَزِنَةَ عَرْشِهِ وَمِدَادَ كَلِمَاتِه",
    "اللَّهُمَّ اجْعَلْنَا شَاكِرِينَ لِنِعْمَتِكَ مُثْنِينَ بِهَا قَابِلِيهَا",
    "رَبَّنَا ظَلَمْنَا أَنْفُسَنَا وَإِنْ لَمْ تَغْفِرْ لَنَا وَتَرْحَمْنَا لَنَكُونَنَّ مِنَ الْخَاسِرِين",
    "اللَّهُمَّ آتِ نَفْسِي تَقْوَاهَا وَزَكِّهَا أَنْتَ خَيْرُ مَنْ زَكَّاهَا",
    "اللَّهُمَّ اغْفِرْ لِي خَطِيئَتِي وَجَهْلِي وَإِسْرَافِي فِي أَمْرِي",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْفَقْرِ وَالْقِلَّةِ وَالذِّلَّةِ",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْجَنَّةَ وَمَا قَرَّبَ إِلَيْهَا مِنْ قَوْلٍ أَوْ عَمَل",
    "رَبَّنَا اغْفِرْ لَنَا وَلِإِخْوَانِنَا الَّذِينَ سَبَقُونَا بِالْإِيمَان",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْبُخْلِ وَأَعُوذُ بِكَ مِنَ الْجُبْن",
    "اللَّهُمَّ أَنْتَ السَّلَامُ وَمِنْكَ السَّلَامُ تَبَارَكْتَ يَا ذَا الْجَلَالِ وَالْإِكْرَام",
    "اللَّهُمَّ اجْعَلْ خَيْرَ عُمُرِي آخِرَهُ وَخَيْرَ عَمَلِي خَوَاتِمَهُ",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ رِضَاكَ وَالْجَنَّةَ وَأَعُوذُ بِكَ مِنْ سَخَطِكَ وَالنَّار",
    "رَبِّ اجْعَلْنِي مُقِيمَ الصَّلَاةِ وَمِنْ ذُرِّيَّتِي رَبَّنَا وَتَقَبَّلْ دُعَاء",
    "اللَّهُمَّ اهْدِنِي لِأَحْسَنِ الْأَخْلَاقِ لَا يَهْدِي لِأَحْسَنِهَا إِلَّا أَنْت",
    "اللَّهُمَّ لَا مَانِعَ لِمَا أَعْطَيْتَ وَلَا مُعْطِيَ لِمَا مَنَعْتَ",
    "اللَّهُمَّ اسْتُرْ عَوْرَاتِنَا وَآمِنْ رَوْعَاتِنَا",
    "رَبَّنَا لَا تُؤَاخِذْنَا إِنْ نَسِينَا أَوْ أَخْطَأْنَا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ يَا اللَّهُ الْأَحَدُ الصَّمَدُ الَّذِي لَمْ يَلِدْ وَلَمْ يُولَد",
    "اللَّهُمَّ اجْعَلْ فِي قَلْبِي نُورًا وَفِي لِسَانِي نُورًا وَفِي بَصَرِي نُورًا",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنْ عِلْمٍ لَا يَنْفَعُ وَمِنْ قَلْبٍ لَا يَخْشَع",
    "اللَّهُمَّ اغْفِرْ لِي ذَنْبِي كُلَّهُ دِقَّهُ وَجِلَّهُ وَأَوَّلَهُ وَآخِرَهُ",
    "رَبِّ أَعُوذُ بِكَ مِنْ هَمَزَاتِ الشَّيَاطِينِ وَأَعُوذُ بِكَ رَبِّ أَنْ يَحْضُرُون",
    "اللَّهُمَّ أَلْهِمْنَا رُشْدَنَا وَأَعِذْنَا مِنْ شَرِّ أَنْفُسِنَا",
    "اللَّهُمَّ مُصَرِّفَ الْقُلُوبِ صَرِّفْ قُلُوبَنَا عَلَى طَاعَتِك",
    "رَبَّنَا أَفْرِغْ عَلَيْنَا صَبْرًا وَثَبِّتْ أَقْدَامَنَا وَانْصُرْنَا عَلَى الْقَوْمِ الْكَافِرِين",
    "اللَّهُمَّ اجْعَلْ أَوَّلَ هَذَا النَّهَارِ صَلَاحًا وَأَوْسَطَهُ فَلَاحًا وَآخِرَهُ نَجَاحًا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنَ الْخَيْرِ كُلِّهِ عَاجِلِهِ وَآجِلِهِ",
    "رَبَّنَا اكْشِفْ عَنَّا الْعَذَابَ إِنَّا مُؤْمِنُون",
    "اللَّهُمَّ احْفَظْنِي مِنْ بَيْنِ يَدَيَّ وَمِنْ خَلْفِي وَعَنْ يَمِينِي وَعَنْ شِمَالِي وَمِنْ فَوْقِي",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الصِّحَّةَ وَالْعَافِيَةَ فِي دِينِي وَدُنْيَايَ وَأَهْلِي وَمَالِي",
    "اللَّهُمَّ اجْعَلْنِي مِمَّنْ يَذْكُرُكَ كَثِيرًا وَيَشْكُرُكَ وَيُسَبِّحُكَ بُكْرَةً وَأَصِيلًا",
    "اللَّهُمَّ أَحْيِنَا عَلَى الْإِسْلَامِ وَأَمِتْنَا عَلَى الْإِيمَانِ",
    "رَبَّنَا هَبْ لَنَا مِنْ لَدُنْكَ رَحْمَةً وَاجْعَلْ لَنَا مِنْ أَمْرِنَا رَشَدًا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنْ فَضْلِكَ وَرَحْمَتِكَ فَإِنَّهُ لَا يَمْلِكُهَا إِلَّا أَنْت",
    "اللَّهُمَّ ارْزُقْنِي حُبَّكَ وَحُبَّ مَنْ يُحِبُّكَ وَحُبَّ مَا يُقَرِّبُنِي إِلَى حُبِّك",
    "رَبِّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي وَاحْلُلْ عُقْدَةً مِنْ لِسَانِي يَفْقَهُوا قَوْلِي",
    "اللَّهُمَّ أَعِذْنِي مِنَ الشَّيْطَانِ الرَّجِيمِ وَهَمْزِهِ وَنَفْخِهِ وَنَفْثِه",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ النَّظَرَ إِلَى وَجْهِكَ الْكَرِيمِ وَالشَّوْقَ إِلَى لِقَائِك",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ خَيْرَ الْمَسْأَلَةِ وَخَيْرَ الدُّعَاءِ وَخَيْرَ النَّجَاح",
    "رَبَّنَا آمَنَّا فَاغْفِرْ لَنَا وَارْحَمْنَا وَأَنْتَ خَيْرُ الرَّاحِمِين",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْحَوْرِ بَعْدَ الْكَوْر",
    "اللَّهُمَّ اجْعَلْنَا هُدَاةً مُهْتَدِينَ غَيْرَ ضَالِّينَ وَلَا مُضِلِّين",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الثَّبَاتَ عَلَى الْإِيمَانِ حَتَّى الْمَمَات",
    "رَبَّنَا لَا تَجْعَلْ فِي قُلُوبِنَا غِلًّا لِلَّذِينَ آمَنُوا رَبَّنَا إِنَّكَ رَءُوفٌ رَحِيم",
    "اللَّهُمَّ اجْعَلْ خَيْرَ أَيَّامِنَا يَوْمَ نَلْقَاك",
    "اللَّهُمَّ أَوْزِعْنَا أَنْ نَشْكُرَ نِعْمَتَكَ الَّتِي أَنْعَمْتَ عَلَيْنَا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْعَافِيَةَ فِي الدُّنْيَا وَالْآخِرَة",
    "رَبِّ أَدْخِلْنِي مُدْخَلَ صِدْقٍ وَأَخْرِجْنِي مُخْرَجَ صِدْقٍ وَاجْعَلْ لِي مِنْ لَدُنْكَ سُلْطَانًا نَصِيرًا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنَ الْخَيْرِ مَا عَلِمْتُ مِنْهُ وَمَا لَمْ أَعْلَم",
    "اللَّهُمَّ نَوِّرْ قَلْبِي بِالْعِلْمِ وَزَيِّنْ نَفْسِي بِالْحِلْمِ",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنْ زَوَالِ نِعْمَتِكَ وَتَحَوُّلِ عَافِيَتِك",
    "رَبَّنَا اغْفِرْ لَنَا ذُنُوبَنَا وَكَفِّرْ عَنَّا سَيِّئَاتِنَا وَتَوَفَّنَا مَعَ الْأَبْرَار",
    "اللَّهُمَّ اجْعَلْنِي صَبُورًا وَاجْعَلْنِي شَكُورًا وَاجْعَلْنِي فِي عَيْنِي صَغِيرًا",
    "اللَّهُمَّ ثَبِّتْ حُجَّتِي وَلَا تُزِغْ قَلْبِي بَعْدَ إِذْ هَدَيْتَنِي",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ يَسَارًا بَعْدَ عُسْرٍ وَفَرَجًا بَعْدَ كَرْب",
    "رَبِّ إِنِّي لِمَا أَنْزَلْتَ إِلَيَّ مِنْ خَيْرٍ فَقِير",
    "اللَّهُمَّ أَعِنِّي عَلَى الدِّينِ بِالدُّنْيَا وَعَلَى الْآخِرَةِ بِالتَّقْوَى",
    "اللَّهُمَّ اجْعَلْ مَحْيَايَ زِيَادَةً لِي فِي كُلِّ خَيْرٍ وَوَفَاتِي رَاحَةً لِي مِنْ كُلِّ شَرّ",
    "اللَّهُمَّ رَبَّنَا آتِنَا مِنْ لَدُنْكَ رَحْمَةً وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ حُبَّكَ وَحُبَّ النَّبِيِّ الْأَمِين",
    "اللَّهُمَّ اجْعَلْنَا مِنْ عِبَادِكَ الْمُتَّقِينَ الْمُحْسِنِين",
    "اللَّهُمَّ اجْعَلْ حُبَّكَ أَحَبَّ الْأَشْيَاءِ إِلَيَّ وَخَشْيَتَكَ أَخْشَى الْأَشْيَاءِ عِنْدِي",
    "رَبَّنَا لَا تُحَمِّلْنَا مَا لَا طَاقَةَ لَنَا بِهِ وَاعْفُ عَنَّا وَاغْفِرْ لَنَا وَارْحَمْنَا",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ صِحَّةً فِي إِيمَانٍ وَإِيمَانًا فِي حُسْنِ خُلُق",
    "اللَّهُمَّ وَفِّقْنَا لِمَا تُحِبُّ وَتَرْضَى مِنَ الْقَوْلِ وَالْعَمَل",
    "رَبَّنَا اغْفِرْ لَنَا وَلِآبَائِنَا وَأُمَّهَاتِنَا وَلِجَمِيعِ الْمُسْلِمِين",
    "اللَّهُمَّ أَحْسِنْ خَاتِمَتَنَا وَاخْتِمْ لَنَا بِالْأَعْمَالِ الصَّالِحَة",
]

def fmt_dhikr(text: str) -> str:
    return f"✨ {text}"

def rnd_heart() -> str:
    return random.choice(HEARTS)

def now_str() -> str:
    return datetime.now().strftime("%Y/%m/%d - %I:%M %p")

def esc(text: str) -> str:
    return html.escape(str(text))


# ─────────────────────────────────────────
#  نظام التخزين
# ─────────────────────────────────────────
class Cache:
    def __init__(self, path: Path):
        self._path = path
        self._data: Dict[str, Any] = {}
        self._load()

    def _load(self):
        try:
            if self._path.exists():
                with open(self._path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
        except Exception as e:
            logger.error(f"Cache load error: {e}")
            self._data = {}

    def _save(self):
        try:
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Cache save error: {e}")

    def get(self, key: str, default=None):
        item = self._data.get(key)
        if item is None:
            return default
        if isinstance(item, dict) and "__ttl__" in item:
            if time.time() > item["__ttl__"]:
                del self._data[key]
                self._save()
                return default
            return item["value"]
        return item

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        if ttl:
            self._data[key] = {"value": value, "__ttl__": time.time() + ttl}
        else:
            self._data[key] = value
        self._save()

    def delete(self, key: str):
        if key in self._data:
            del self._data[key]
            self._save()


cache = Cache(CACHE_FILE)

# ─────────────────────────────────────────
#  مساعدات البيانات
# ─────────────────────────────────────────
def get_banned() -> list:
    return cache.get("banned_users", [])

def is_banned(uid: int) -> bool:
    return uid in get_banned()

def ban(uid: int):
    lst = get_banned()
    if uid not in lst:
        lst.append(uid)
        cache.set("banned_users", lst)

def unban(uid: int):
    lst = get_banned()
    if uid in lst:
        lst.remove(uid)
        cache.set("banned_users", lst)

def unban_all():
    cache.set("banned_users", [])

# ─── حظر فردي (المستخدم يحجب مرسلاً بعينه من رابطه الشخصي) ───
def get_user_blocks(owner_id: int) -> list:
    return cache.get(f"blocks_{owner_id}", [])

def is_blocked_by(owner_id: int, sender_id: int) -> bool:
    return sender_id in get_user_blocks(owner_id)

def block_sender(owner_id: int, sender_id: int):
    lst = get_user_blocks(owner_id)
    if sender_id not in lst:
        lst.append(sender_id)
        cache.set(f"blocks_{owner_id}", lst)

def unblock_sender(owner_id: int, sender_id: int):
    lst = get_user_blocks(owner_id)
    if sender_id in lst:
        lst.remove(sender_id)
        cache.set(f"blocks_{owner_id}", lst)

def get_user_dhikr(uid: int) -> str:
    return fmt_dhikr(random.choice(ADHKAR))

def set_session(uid: int, target: int):
    cache.set(f"sess_{uid}", target)

def get_session(uid: int) -> Optional[int]:
    return cache.get(f"sess_{uid}")

def clear_session(uid: int):
    cache.delete(f"sess_{uid}")

# ─────────────────────────────────────────
#  خريطة الرسائل — قلب نظام الردود
#
#  نحتاج لتتبع ثلاثة أشياء لكل رسالة أرسلها البوت:
#    sender   : من أرسل الرسالة الأصلية
#    reply_to : معرف الرسالة التي يجب الرد عليها في محادثة sender
#               (حتى يظهر الخيط بشكل صحيح عند الرد)
# ─────────────────────────────────────────
MAP_TTL = 7 * 24 * 3600  # 7 أيام — كافٍ لأي محادثة وخفيف على الذاكرة

def store_map(target_chat_id: int, bot_msg_id: int, sender_id: int, reply_to_in_sender_chat: int = 0):
    """
    target_chat_id          : معرف محادثة المستلم (حيث أُرسلت رسالة البوت)
    bot_msg_id              : معرف رسالة البوت في تلك المحادثة
    sender_id               : معرف صاحب الرسالة الأصلية
    reply_to_in_sender_chat : معرف الرسالة في محادثة المرسل التي يُشار إليها عند الرد
    """
    cache.set(f"map_{target_chat_id}_{bot_msg_id}", {
        "from": sender_id,
        "reply_to": reply_to_in_sender_chat,
    }, ttl=MAP_TTL)

def get_map(chat_id: int, bot_msg_id: int) -> Optional[dict]:
    # المفتاح الجديد: مركّب (آمن — لا تداخل بين المحادثات)
    result = cache.get(f"map_{chat_id}_{bot_msg_id}")
    if result is not None:
        return result
    # مفتاح قديم: نستخدمه للتوجيه فقط، نُعطّل الخيط (reply_to=0)
    # لأن reply_to المخزّن قد يشير لرسالة في محادثة مختلفة
    old = cache.get(f"map_{bot_msg_id}")
    if old is not None:
        return {"from": old["from"], "reply_to": 0}
    return None


# ─────────────────────────────────────────
#  لوحات الأزرار
# ─────────────────────────────────────────
def kb_main(uid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 رابطي الشخصي", callback_data="my_link")],
        [
            InlineKeyboardButton("📋 المساعدة", callback_data="help"),
            InlineKeyboardButton("📢 قناتنا", url=f"https://t.me/{CHANNEL_USERNAME}"),
        ],
        [InlineKeyboardButton("🔄 مشاركة البوت", switch_inline_query="")],
    ])

def kb_back() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ])

def kb_link(uid: int) -> InlineKeyboardMarkup:
    bu = BOT_USERNAME or "bot"
    link = f"https://t.me/{bu}?start={uid}"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📤 مشاركة الرابط", switch_inline_query="")],
        [InlineKeyboardButton("🔗 فتح الرابط", url=link)],
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")],
    ])

def kb_received(sender_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🚨 إبلاغ", callback_data=f"report_{sender_id}"),
            InlineKeyboardButton("🚫 حظر", callback_data=f"block_{sender_id}"),
        ],
    ])

def kb_admin_report(sender_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔨 حظر كامل من البوت", callback_data=f"admin_ban_{sender_id}")],
    ])


# ─────────────────────────────────────────
#  نصوص
# ─────────────────────────────────────────
def txt_welcome(name: str) -> str:
    return (
        f"أهلاً <b>{esc(name)}</b>! 👋\n\n"
        f"📮 <b>بوت صارحني</b> — مساحتك للصراحة الآمنة\n\n"
        f"استقبل رسائل مجهولة من أصدقائك،\n"
        f"وردّ عليها دون الكشف عن هويتك أبداً.\n\n"
        f"اختر من القائمة أدناه 👇"
    )

def txt_help() -> str:
    return (
        "📋 <b>المساعدة</b>\n\n"
        "🔹 /start — الصفحة الرئيسية\n"
        "🔹 /link — رابطك الشخصي\n"
        "🔹 /help — هذه القائمة\n\n"
        "💡 <b>كيف تردّ؟</b>\n"
        "👈 اسحب الرسالة يميناً واكتب ردّك\n"
        "📎 يمكنك إرسال صور وفيديو وصوت وملفات\n"
        "🔒 هويتك محمية تماماً في كلا الاتجاهين"
    )

def build_caption(sender_id: int, label: str, user_caption: str = "") -> str:
    """تعليق موحد للرسائل النصية والوسائط"""
    verse = get_user_dhikr(sender_id)
    lines = [
        f"{verse}\n\n"
        f"{label} {now_str()}"
    ]
    if user_caption:
        lines.append(f"\n\n{esc(user_caption)}")
    lines.append("\n\n<i>👈 اسحب للرد</i>")
    return "".join(lines)

def caption_incoming(sender_id: int, user_text: str = "") -> str:
    return build_caption(sender_id, "📩 <b>صارحني</b> —", user_text)

def caption_reply(sender_id: int, user_text: str = "") -> str:
    return build_caption(sender_id, "↩️ <b>رد مجهول</b> —", user_text)


# ─────────────────────────────────────────
#  إرسال/نسخ الرسائل بأمان
# ─────────────────────────────────────────
def _detect_type(msg: Message) -> str:
    """كشف نوع الرسالة"""
    if msg.photo:       return "photo"
    if msg.video:       return "video"
    if msg.audio:       return "audio"
    if msg.voice:       return "voice"
    if msg.document:    return "document"
    if msg.animation:   return "animation"
    if msg.sticker:     return "sticker"
    if msg.video_note:  return "video_note"
    return "text"

async def relay_message(
    ctx: ContextTypes.DEFAULT_TYPE,
    src_msg: Message,
    target_id: int,
    caption: str,
    reply_to: int = 0,
    markup=None,
) -> list:
    """
    ينقل الرسالة (نص أو وسيط) من المرسل إلى الهدف.
    يُرجع قائمة بكل الرسائل المُرسلة حتى تُخزَّن الخريطة لكلٍّ منها،
    فيشتغل الرد بالسحب على أي رسالة في أي وقت.
    """
    msg_type = _detect_type(src_msg)
    base_kw: Dict[str, Any] = {"chat_id": target_id}
    if reply_to:
        base_kw["reply_to_message_id"] = reply_to
    if markup:
        base_kw["reply_markup"] = markup

    async def try_send(send_fn, **kw) -> Optional[Message]:
        try:
            return await send_fn(**{**base_kw, **kw})
        except BadRequest:
            kw2 = {**base_kw, **kw}
            kw2.pop("reply_to_message_id", None)
            try:
                return await send_fn(**kw2)
            except (BadRequest, Forbidden) as e:
                logger.error(f"relay_message error ({msg_type}): {e}")
                return None

    # ── نص عادي ───────────────────────────
    if msg_type == "text":
        m = await try_send(ctx.bot.send_message, text=caption, parse_mode=ParseMode.HTML)
        return [m] if m else []

    # ── ملصق أو فيديو دائري (بدون تعليق) ──
    if msg_type in ("sticker", "video_note"):
        results = []
        copy_kw: Dict[str, Any] = {
            "chat_id": target_id,
            "from_chat_id": src_msg.chat_id,
            "message_id": src_msg.message_id,
        }
        if reply_to:
            copy_kw["reply_to_message_id"] = reply_to
        media_msg: Optional[Message] = None
        try:
            media_msg = await ctx.bot.copy_message(**copy_kw)
        except BadRequest:
            copy_kw.pop("reply_to_message_id", None)
            try:
                media_msg = await ctx.bot.copy_message(**copy_kw)
            except Exception as e:
                logger.error(f"relay sticker error: {e}")
                return []
        if media_msg:
            results.append(media_msg)
        # رسالة المعلومات منفصلة (تحمل الأزرار)
        try:
            info_msg = await ctx.bot.send_message(
                chat_id=target_id,
                text=caption,
                parse_mode=ParseMode.HTML,
                reply_markup=markup,
            )
            results.append(info_msg)
        except Exception as e:
            logger.error(f"relay sticker info error: {e}")
        return results

    # ── وسائط تدعم التعليق ─────────────────
    copy_kw = {
        "chat_id": target_id,
        "from_chat_id": src_msg.chat_id,
        "message_id": src_msg.message_id,
        "caption": caption,
        "parse_mode": ParseMode.HTML,
    }
    if reply_to:
        copy_kw["reply_to_message_id"] = reply_to
    if markup:
        copy_kw["reply_markup"] = markup

    try:
        m = await ctx.bot.copy_message(**copy_kw)
        return [m] if m else []
    except BadRequest:
        copy_kw.pop("reply_to_message_id", None)
        try:
            m = await ctx.bot.copy_message(**copy_kw)
            return [m] if m else []
        except Exception as e:
            logger.error(f"relay_message copy error ({msg_type}): {e}")
            return []


# ─────────────────────────────────────────
#  القائمة الرئيسية
# ─────────────────────────────────────────
async def send_main_menu(update: Update, uid: int, edit: bool = False):
    name = update.effective_user.first_name or "صديق"
    text = txt_welcome(name)
    kb = kb_main(uid)
    if edit and update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)
    else:
        target = update.message or (update.callback_query.message if update.callback_query else None)
        if target:
            await target.reply_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)


# ─────────────────────────────────────────
#  الأوامر
# ─────────────────────────────────────────
async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if is_banned(user.id):
        await update.message.reply_text("🚫 أنت محظور من استخدام هذا البوت.")
        return

    args = ctx.args
    if args:
        try:
            target_id = int(args[0])
        except ValueError:
            await send_main_menu(update, user.id)
            return

        if target_id == user.id:
            await update.message.reply_text(
                "😅 لا يمكنك إرسال رسالة لنفسك!\nشارك رابطك مع أصدقائك ليرسلوا لك.",
                reply_markup=kb_main(user.id),
            )
            return

        set_session(user.id, target_id)
        await update.message.reply_text(
            "💌 <b>أنت الآن في وضع الصراحة المجهولة</b>\n\n"
            "📝 اكتب رسالتك أو أرسل صورة / فيديو / صوت\n"
            "🔒 هويتك محمية — لن يعرف أحد من أنت",
            parse_mode=ParseMode.HTML,
        )
        return

    await send_main_menu(update, user.id)


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.edit_message_text(txt_help(), reply_markup=kb_back(), parse_mode=ParseMode.HTML)
    else:
        await update.message.reply_text(txt_help(), reply_markup=kb_back(), parse_mode=ParseMode.HTML)


async def cmd_link(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if is_banned(user.id):
        return
    bu = BOT_USERNAME or "bot"
    link = f"https://t.me/{bu}?start={user.id}"
    text = (
        f"🔗 <b>رابطك الشخصي الفريد</b>\n\n"
        f"<code>{esc(link)}</code>\n\n"
        f"📢 انشر هذا الرابط في مجموعاتك أو قنواتك\n"
        f"وسيرسل أصدقاؤك رسائل مجهولة مباشرة إليك!"
    )
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=kb_link(user.id), parse_mode=ParseMode.HTML)
    else:
        await update.message.reply_text(text, reply_markup=kb_link(user.id), parse_mode=ParseMode.HTML)


async def cmd_ban(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ ارد على رسالة المستخدم المراد حظره.")
        return
    mp = get_map(update.message.chat_id, update.message.reply_to_message.message_id)
    if not mp:
        await update.message.reply_text("❌ تعذّر استخراج معرف المرسل.")
        return
    target = mp["from"]
    ban(target)
    clear_session(target)
    await update.message.reply_text(f"✅ تم حظر المستخدم <code>{target}</code>.", parse_mode=ParseMode.HTML)


async def cmd_unban(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ ارد على رسالة المستخدم المراد رفع حظره.")
        return
    mp = get_map(update.message.chat_id, update.message.reply_to_message.message_id)
    if not mp:
        await update.message.reply_text("❌ تعذّر استخراج معرف المرسل.")
        return
    target = mp["from"]
    unban(target)
    await update.message.reply_text(f"✅ تم رفع الحظر عن <code>{target}</code>.", parse_mode=ParseMode.HTML)


async def cmd_unbanall(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    unban_all()
    await update.message.reply_text("✅ تم رفع الحظر عن جميع المستخدمين.")


async def cmd_block(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """المستخدم يحظر مرسلاً بعينه من رسائله الشخصية (بالرد على رسالته)"""
    user = update.effective_user
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ ارد على رسالة الشخص المراد حظره ثم اكتب /block")
        return
    mp = get_map(update.message.chat_id, update.message.reply_to_message.message_id)
    if not mp:
        await update.message.reply_text("❌ تعذّر استخراج معرف المرسل (قد تكون الرسالة قديمة).")
        return
    sender_id = mp["from"]
    if sender_id == user.id:
        await update.message.reply_text("😅 لا يمكنك حظر نفسك!")
        return
    block_sender(user.id, sender_id)
    clear_session(sender_id)
    await update.message.reply_text(
        f"✅ تم حظر هذا المرسل من إرسال رسائل عبر رابطك الشخصي.\n"
        f"لرفع الحظر: ارد على أي رسالته واكتب /unblock",
        parse_mode=ParseMode.HTML,
    )


async def cmd_unblock(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """المستخدم يرفع حظر مرسل بعينه (بالرد على رسالته)"""
    user = update.effective_user
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ ارد على رسالة الشخص المراد رفع حظره ثم اكتب /unblock")
        return
    mp = get_map(update.message.chat_id, update.message.reply_to_message.message_id)
    if not mp:
        await update.message.reply_text("❌ تعذّر استخراج معرف المرسل (قد تكون الرسالة قديمة).")
        return
    sender_id = mp["from"]
    unblock_sender(user.id, sender_id)
    await update.message.reply_text("✅ تم رفع الحظر، سيتمكن هذا الشخص من الإرسال إليك مجدداً.")


async def cmd_who(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """للإدمن فقط: ارد على رسالة واكتب /who لمعرفة هوية المرسل"""
    if update.effective_user.id != ADMIN_ID:
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("⚠️ ارد على رسالة المجهول ثم اكتب /who")
        return
    mp = get_map(update.message.chat_id, update.message.reply_to_message.message_id)
    if not mp:
        await update.message.reply_text("❌ لا توجد بيانات لهذه الرسالة (قد تكون قديمة).")
        return
    sender_id = mp["from"]
    try:
        chat = await ctx.bot.get_chat(sender_id)
        name     = esc(chat.full_name or "—")
        username = f"@{chat.username}" if chat.username else "—"
        info = (
            f"👁 <b>كشف الهوية</b>\n\n"
            f"👤 الاسم: <b>{name}</b>\n"
            f"🔗 اليوزر: {username}\n"
            f"🆔 المعرف: <code>{sender_id}</code>\n"
            f"📲 <a href='tg://user?id={sender_id}'>فتح المحادثة</a>"
        )
        await update.message.reply_text(info, parse_mode=ParseMode.HTML)
    except Exception as e:
        logger.error(f"cmd_who error: {e}")
        await update.message.reply_text(f"❌ تعذّر جلب المعلومات: {e}")


# ─────────────────────────────────────────
#  معالج موحد للرسائل (نص + وسائط)
# ─────────────────────────────────────────
async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = update.message
    if not msg:
        return

    if is_banned(user.id):
        await msg.reply_text("🚫 أنت محظور من استخدام هذا البوت.")
        return

    msg_type = _detect_type(msg)

    # الرسالة لا تحتوي على شيء مفيد
    if msg_type == "text" and not msg.text:
        return

    # نص الرسالة أو التعليق المرفق بالوسيط
    user_text = (msg.text or msg.caption or "").strip()

    # ════════════════════════════════════════
    #  الرد بسحب الرسالة
    # ════════════════════════════════════════
    if msg.reply_to_message and msg.reply_to_message.from_user:
        replied = msg.reply_to_message
        if replied.from_user.id == BOT_ID:
            mp = get_map(msg.chat_id, replied.message_id)
            if mp:
                target_id: int = mp["from"]

                if is_banned(target_id):
                    await msg.reply_text("🚫 هذا المستخدم محظور.")
                    return

                # معرف الرسالة في محادثة المستلم التي سيُشار إليها كـ reply
                # دعم الكاش القديم الذي يستخدم مفتاح "origin"
                reply_to_in_target = mp.get("reply_to", mp.get("origin", 0))

                caption = caption_reply(user.id, user_text)
                kb = kb_received(user.id)

                sent_list = await relay_message(ctx, msg, target_id, caption, reply_to_in_target, kb)

                if sent_list:
                    # نخزّن الخريطة لكل رسالة مُرسلة (ملصق + نص، أو رسالة واحدة)
                    # حتى يشتغل الرد بالسحب على أي رسالة في أي وقت
                    for sent in sent_list:
                        store_map(
                            target_chat_id=target_id,
                            bot_msg_id=sent.message_id,
                            sender_id=user.id,
                            reply_to_in_sender_chat=msg.message_id,
                        )
                    await msg.reply_text(f"✅ وصل ردّك {rnd_heart()}")
                else:
                    await msg.reply_text("❌ لم يصل الرد. ربما حظر المستخدم البوت.")
                return

    # ════════════════════════════════════════
    #  وضع الإرسال الأولي (عبر رابط الصراحة)
    # ════════════════════════════════════════
    session = get_session(user.id)
    if session:
        target = session
        # فحص الحجب الفردي — هل حجب صاحب الرابط هذا المرسل؟
        if is_blocked_by(target, user.id):
            await msg.reply_text("🚫 لا يمكنك إرسال رسائل لهذا الشخص.")
            clear_session(user.id)
            return
        caption = caption_incoming(user.id, user_text)
        kb = kb_received(user.id)

        sent_list = await relay_message(ctx, msg, target, caption, 0, kb)

        if sent_list:
            # نخزّن الخريطة لكل رسالة مُرسلة (ملصق + نص، أو رسالة واحدة)
            for sent in sent_list:
                store_map(
                    target_chat_id=target,
                    bot_msg_id=sent.message_id,
                    sender_id=user.id,
                    reply_to_in_sender_chat=msg.message_id,
                )
            # لا نمسح الجلسة — يبقى المستخدم في وضع الإرسال ويقدر يرسل أكثر من رسالة
            await msg.reply_text(f"✅ وصلت رسالتك! {rnd_heart()}")
        else:
            await msg.reply_text("❌ لم تُرسَل. ربما حذف المستخدم البوت.")
        return

    # ════════════════════════════════════════
    #  لا يوجد وضع نشط
    # ════════════════════════════════════════
    await send_main_menu(update, user.id)


# ─────────────────────────────────────────
#  معالج الأزرار
# ─────────────────────────────────────────
async def handle_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    user = update.effective_user
    data = q.data

    if is_banned(user.id):
        await q.answer("🚫 أنت محظور.", show_alert=True)
        return

    if data == "main_menu":
        await q.answer()
        await send_main_menu(update, user.id, edit=True)

    elif data == "my_link":
        await q.answer()
        await cmd_link(update, ctx)

    elif data == "help":
        await q.answer()
        await cmd_help(update, ctx)

    elif data.startswith("report_"):
        try:
            sender_id = int(data.split("_")[1])

            # جلب معلومات المُبلَّغ عنه
            name_str = "—"
            username_str = "—"
            try:
                chat_info = await ctx.bot.get_chat(sender_id)
                name_str = esc(chat_info.full_name or "—")
                username_str = f"@{chat_info.username}" if chat_info.username else "—"
            except Exception:
                pass

            # نص الرسالة المُبلَّغ عنها (من رسالة البوت التي تحتوي الزر)
            bot_msg = q.message
            msg_text_raw = ""
            if bot_msg:
                msg_text_raw = (bot_msg.text or bot_msg.caption or "").strip()
            msg_preview = esc(msg_text_raw[:300]) if msg_text_raw else "<i>وسيط (صورة/فيديو/...)</i>"

            report = (
                f"🚨 <b>بلاغ جديد</b>\n\n"
                f"👤 <b>المُبلَّغ عنه</b>\n"
                f"   الاسم: <b>{name_str}</b>\n"
                f"   اليوزر: {username_str}\n"
                f"   الآيدي: <code>{sender_id}</code>\n"
                f"   <a href='tg://user?id={sender_id}'>فتح المحادثة</a>\n\n"
                f"💬 <b>نص الرسالة</b>\n{msg_preview}\n\n"
                f"🕐 {now_str()}"
            )
            await ctx.bot.send_message(
                ADMIN_ID,
                report,
                parse_mode=ParseMode.HTML,
                reply_markup=kb_admin_report(sender_id),
            )
            await q.answer("✅ تم إرسال البلاغ للإدارة", show_alert=True)
        except Exception as e:
            logger.error(f"Report callback error: {e}")
            await q.answer("❌ حدث خطأ", show_alert=True)

    elif data.startswith("block_"):
        try:
            sender_id = int(data.split("_")[1])
            if sender_id == user.id:
                await q.answer("😅 لا يمكنك حظر نفسك!", show_alert=True)
                return
            block_sender(user.id, sender_id)
            clear_session(sender_id)
            await q.answer("✅ تم حظر هذا المرسل من رابطك الشخصي", show_alert=True)
            # تحديث أزرار الرسالة لتعكس الحظر
            try:
                await q.message.edit_reply_markup(
                    reply_markup=InlineKeyboardMarkup([
                        [
                            InlineKeyboardButton("🚨 إبلاغ", callback_data=f"report_{sender_id}"),
                            InlineKeyboardButton("✅ محظور", callback_data=f"unblock_{sender_id}"),
                        ],
                    ])
                )
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Block callback error: {e}")
            await q.answer("❌ حدث خطأ", show_alert=True)

    elif data.startswith("unblock_"):
        try:
            sender_id = int(data.split("_")[1])
            unblock_sender(user.id, sender_id)
            await q.answer("✅ تم رفع الحظر عن هذا المرسل", show_alert=True)
            try:
                await q.message.edit_reply_markup(
                    reply_markup=InlineKeyboardMarkup([
                        [
                            InlineKeyboardButton("🚨 إبلاغ", callback_data=f"report_{sender_id}"),
                            InlineKeyboardButton("🚫 حظر", callback_data=f"block_{sender_id}"),
                        ],
                    ])
                )
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Unblock callback error: {e}")
            await q.answer("❌ حدث خطأ", show_alert=True)

    elif data.startswith("admin_ban_"):
        if user.id != ADMIN_ID:
            await q.answer("🚫 هذا الزر للإدمن فقط.", show_alert=True)
            return
        try:
            sender_id = int(data.split("_")[2])
            if is_banned(sender_id):
                await q.answer("ℹ️ هذا المستخدم محظور بالفعل.", show_alert=True)
                return
            ban(sender_id)
            clear_session(sender_id)
            await q.answer(f"✅ تم الحظر الكامل للمستخدم {sender_id}", show_alert=True)
            try:
                await q.message.edit_reply_markup(
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔴 محظور كلياً", callback_data=f"admin_unban_{sender_id}")],
                    ])
                )
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Admin ban callback error: {e}")
            await q.answer("❌ حدث خطأ", show_alert=True)

    elif data.startswith("admin_unban_"):
        if user.id != ADMIN_ID:
            await q.answer("🚫 هذا الزر للإدمن فقط.", show_alert=True)
            return
        try:
            sender_id = int(data.split("_")[2])
            unban(sender_id)
            await q.answer(f"✅ تم رفع الحظر الكامل عن المستخدم {sender_id}", show_alert=True)
            try:
                await q.message.edit_reply_markup(
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔨 حظر كامل من البوت", callback_data=f"admin_ban_{sender_id}")],
                    ])
                )
            except Exception:
                pass
        except Exception as e:
            logger.error(f"Admin unban callback error: {e}")
            await q.answer("❌ حدث خطأ", show_alert=True)

    else:
        await q.answer(rnd_heart(), show_alert=False)


# ─────────────────────────────────────────
#  Inline Mode
# ─────────────────────────────────────────
async def handle_inline(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.inline_query
    user = q.from_user
    bu = BOT_USERNAME or "bot"
    link = f"https://t.me/{bu}?start={user.id}"
    verse = get_user_dhikr(user.id)
    custom = q.query.strip()

    if custom:
        msg_text    = custom
        description = custom[:80] + ("…" if len(custom) > 80 else "")
    else:
        msg_text    = "💌 أرسل لي رسالة مجهولة"
        description = "✏️ اكتب نصك بعد اسم البوت لتخصيص الرسالة"

    results = [
        InlineQueryResultArticle(
            id="share_link",
            title=verse,
            description=f"📤 {description}",
            input_message_content=InputTextMessageContent(msg_text),
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💌 أرسل لي هنا", url=link)]
            ]),
        )
    ]
    await q.answer(results, cache_time=0, is_personal=True)


# ─────────────────────────────────────────
#  نقطة الدخول
# ─────────────────────────────────────────
def main():
    global BOT_USERNAME, BOT_ID

    if not BOT_TOKEN:
        logger.error("BOT_TOKEN غير موجود!")
        return

    app = Application.builder().token(BOT_TOKEN).build()

    # أوامر
    app.add_handler(CommandHandler("start",    cmd_start))
    app.add_handler(CommandHandler("help",     cmd_help))
    app.add_handler(CommandHandler("link",     cmd_link))
    app.add_handler(CommandHandler("ban",      cmd_ban))
    app.add_handler(CommandHandler("unban",    cmd_unban))
    app.add_handler(CommandHandler("unbanall", cmd_unbanall))
    app.add_handler(CommandHandler("who",      cmd_who))
    app.add_handler(CommandHandler("block",    cmd_block))
    app.add_handler(CommandHandler("unblock",  cmd_unblock))

    # أزرار
    app.add_handler(CallbackQueryHandler(handle_callback))

    # Inline
    app.add_handler(InlineQueryHandler(handle_inline))

    # رسائل — نص وكل أنواع الوسائط
    media_filter = (
        filters.TEXT
        | filters.PHOTO
        | filters.VIDEO
        | filters.AUDIO
        | filters.VOICE
        | filters.Document.ALL
        | filters.ANIMATION
        | filters.Sticker.ALL
        | filters.VIDEO_NOTE
    )
    app.add_handler(MessageHandler(media_filter & ~filters.COMMAND, handle_message))

    async def cleanup_loop():
        """تنظيف دوري كل ساعة — يحذف المنتهية الصلاحية ويحدّ الحجم الكلي"""
        MAX_CACHE_ENTRIES = 3000  # حد أقصى لعدد الإدخالات
        while True:
            await asyncio.sleep(3600)
            try:
                now = time.time()
                # 1) حذف المنتهية الصلاحية
                expired = [
                    k for k, v in list(cache._data.items())
                    if isinstance(v, dict) and "__ttl__" in v and now > v["__ttl__"]
                ]
                for k in expired:
                    del cache._data[k]

                # 2) إذا تجاوز الحجم الحد الأقصى: احذف أقدم خرائط الرسائل
                if len(cache._data) > MAX_CACHE_ENTRIES:
                    map_keys = [k for k in cache._data if k.startswith("map_")]
                    # احذف الزيادة (الأقدم أولاً بالترتيب الأبجدي كتقريب)
                    to_delete = sorted(map_keys)[:len(cache._data) - MAX_CACHE_ENTRIES]
                    for k in to_delete:
                        del cache._data[k]
                    expired.extend(to_delete)

                if expired:
                    cache._save()
                    logger.info(f"🧹 تنظيف الكاش: حُذف {len(expired)} إدخال")
            except Exception as e:
                logger.error(f"cleanup_loop error: {e}")

    async def post_init(application: Application) -> None:
        global BOT_USERNAME, BOT_ID
        info = await application.bot.get_me()
        BOT_USERNAME = info.username
        BOT_ID = info.id
        logger.info(f"✅ البوت: @{BOT_USERNAME} (id={BOT_ID}) | ADMIN: {ADMIN_ID}")
        await application.bot.set_my_commands([
            BotCommand("start", "الصفحة الرئيسية"),
            BotCommand("link",  "رابطك الشخصي الفريد"),
            BotCommand("help",  "المساعدة والأوامر"),
        ])
        await application.bot.delete_webhook(drop_pending_updates=True)
        asyncio.get_event_loop().create_task(cleanup_loop())
        logger.info("🔄 Polling mode — جاهز")

    app.post_init = post_init

    logger.info("🚀 تشغيل البوت...")
    app.run_polling(
        allowed_updates=["message", "callback_query", "inline_query"],
        drop_pending_updates=True,
        poll_interval=1.0,
        timeout=20,
    )


if __name__ == "__main__":
    main()