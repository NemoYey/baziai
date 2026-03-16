class BaziData {
  final String year;
  final String month;
  final String day;
  final String time;

  BaziData({
    required this.year,
    required this.month,
    required this.day,
    required this.time,
  });

  factory BaziData.fromJson(Map<String, dynamic> json) {
    return BaziData(
      year: json['year'] as String,
      month: json['month'] as String,
      day: json['day'] as String,
      time: json['time'] as String,
    );
  }
}

class PredictResponse {
  final String range;
  final String targetDate;
  final String targetEnergy;
  final String aiAdvice;
  final Map<String, int> energyScore;

  PredictResponse({
    required this.range,
    required this.targetDate,
    required this.targetEnergy,
    required this.aiAdvice,
    required this.energyScore,
  });

  factory PredictResponse.fromJson(Map<String, dynamic> json) {
    return PredictResponse(
      range: json['range'] as String,
      targetDate: json['target_date'] as String,
      targetEnergy: json['target_energy'] as String,
      aiAdvice: json['ai_advice'] as String,
      energyScore: Map<String, int>.from(json['energy_score']),
    );
  }
}

class AskResponse {
  final String answer;

  AskResponse({required this.answer});

  factory AskResponse.fromJson(Map<String, dynamic> json) {
    return AskResponse(
      answer: json['answer'] as String,
    );
  }
}

class WuXingData {
  final String year;
  final String month;
  final String day;
  final String time;
  final Map<String, int> counts;
  final List<String> missing;

  WuXingData({
    required this.year,
    required this.month,
    required this.day,
    required this.time,
    required this.counts,
    required this.missing,
  });

  factory WuXingData.fromJson(Map<String, dynamic> json) {
    return WuXingData(
      year: json['year'] as String,
      month: json['month'] as String,
      day: json['day'] as String,
      time: json['time'] as String,
      counts: Map<String, int>.from(json['counts']),
      missing: List<String>.from(json['missing']),
    );
  }
}

class DiShiData {
  final String year;
  final String month;
  final String day;
  final String time;

  DiShiData({
    required this.year,
    required this.month,
    required this.day,
    required this.time,
  });

  factory DiShiData.fromJson(Map<String, dynamic> json) {
    return DiShiData(
      year: json['year'] as String,
      month: json['month'] as String,
      day: json['day'] as String,
      time: json['time'] as String,
    );
  }
}

class HiddenStemsData {
  final List<String> year;
  final List<String> month;
  final List<String> day;
  final List<String> time;

  HiddenStemsData({
    required this.year,
    required this.month,
    required this.day,
    required this.time,
  });

  factory HiddenStemsData.fromJson(Map<String, dynamic> json) {
    return HiddenStemsData(
      year: List<String>.from(json['year']),
      month: List<String>.from(json['month']),
      day: List<String>.from(json['day']),
      time: List<String>.from(json['time']),
    );
  }
}

class BaziResponse {
  final String service;
  final String status;
  final String currentTime;
  final BaziData bazi;

  BaziResponse({
    required this.service,
    required this.status,
    required this.currentTime,
    required this.bazi,
  });

  factory BaziResponse.fromJson(Map<String, dynamic> json) {
    return BaziResponse(
      service: json['service'] as String,
      status: json['status'] as String,
      currentTime: json['current_time'] as String,
      bazi: BaziData.fromJson(json['bazi'] as Map<String, dynamic>),
    );
  }
}

class BaziCalculationResponse {
  final String status;
  final String solarDate;
  final String lunarDate;
  final BaziData bazi;
  final WuXingData wuxing;
  final String dayMaster;
  final String strength;
  final List<String> usefulGod;
  final DiShiData diShi;
  final HiddenStemsData hiddenStems;

  BaziCalculationResponse({
    required this.status,
    required this.solarDate,
    required this.lunarDate,
    required this.bazi,
    required this.wuxing,
    required this.dayMaster,
    required this.strength,
    required this.usefulGod,
    required this.diShi,
    required this.hiddenStems,
  });

  factory BaziCalculationResponse.fromJson(Map<String, dynamic> json) {
    return BaziCalculationResponse(
      status: json['status'] as String,
      solarDate: json['solar_date'] as String,
      lunarDate: json['lunar_date'] as String,
      bazi: BaziData.fromJson(json['bazi'] as Map<String, dynamic>),
      wuxing: WuXingData.fromJson(json['wuxing'] as Map<String, dynamic>),
      dayMaster: json['day_master'] as String,
      strength: json['strength'] as String? ?? 'Unknown',
      usefulGod: (json['useful_god'] as List<dynamic>?)?.map((e) => e as String).toList() ?? [],
      diShi: DiShiData.fromJson(json['di_shi'] as Map<String, dynamic>),
      hiddenStems: HiddenStemsData.fromJson(json['hidden_stems'] as Map<String, dynamic>),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'status': status,
      'solar_date': solarDate,
      'lunar_date': lunarDate,
      'bazi': {
        'year': bazi.year,
        'month': bazi.month,
        'day': bazi.day,
        'time': bazi.time,
      },
      'wuxing': {
        'year': wuxing.year,
        'month': wuxing.month,
        'day': wuxing.day,
        'time': wuxing.time,
        'counts': wuxing.counts,
        'missing': wuxing.missing,
      },
      'day_master': dayMaster,
      'strength': strength,
      'useful_god': usefulGod,
      'di_shi': {
        'year': diShi.year,
        'month': diShi.month,
        'day': diShi.day,
        'time': diShi.time,
      },
      'hidden_stems': {
        'year': hiddenStems.year,
        'month': hiddenStems.month,
        'day': hiddenStems.day,
        'time': hiddenStems.time,
      }
    };
  }
}

class AiResponse {
  final String responseText;
  final AiMetaData metaData;
  final ActionCard actionCard;
  final bool safetyAlert;

  AiResponse({
    required this.responseText,
    required this.metaData,
    required this.actionCard,
    required this.safetyAlert,
  });

  factory AiResponse.fromJson(Map<String, dynamic> json) {
    return AiResponse(
      responseText: json['response_text'] as String,
      metaData: AiMetaData.fromJson(json['meta_data'] as Map<String, dynamic>),
      actionCard: ActionCard.fromJson(json['action_card'] as Map<String, dynamic>),
      safetyAlert: json['safety_alert'] as bool? ?? false,
    );
  }
}

class AiMetaData {
  final String moodTag;
  final String suggestedTheme;
  final String riveAction;
  final String backgroundMusic;

  AiMetaData({
    required this.moodTag,
    required this.suggestedTheme,
    required this.riveAction,
    required this.backgroundMusic,
  });

  factory AiMetaData.fromJson(Map<String, dynamic> json) {
    return AiMetaData(
      moodTag: json['mood_tag'] as String,
      suggestedTheme: json['suggested_theme'] as String,
      riveAction: json['rive_action'] as String,
      backgroundMusic: json['background_music'] as String,
    );
  }
}

class ActionCard {
  final String title;
  final String description;
  final String type;

  ActionCard({
    required this.title,
    required this.description,
    required this.type,
  });

  factory ActionCard.fromJson(Map<String, dynamic> json) {
    return ActionCard(
      title: json['title'] as String,
      description: json['description'] as String,
      type: json['type'] as String,
    );
  }
}
