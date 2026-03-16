import 'dart:convert';
import 'package:http/http.dart' as http;
import 'bazi_model.dart';
import 'dart:io' show Platform;
import 'package:flutter/foundation.dart' show kIsWeb;

class BaziService {
  String get baseUrl {
    if (kIsWeb) {
      return 'http://localhost:8001';  // 修正为Python后端端口
    } else if (Platform.isAndroid) {
      return 'http://10.0.2.2:8001';   // 修正为Python后端端口
    } else if (Platform.isIOS) {
      return 'http://localhost:8001';  // iOS simulator
    } else {
      return 'http://localhost:8001';  // Windows/Linux桌面端
    }
  }

  String get _baseUrl {
    return baseUrl; // 保持向后兼容
  }

  Future<PredictResponse> predictTrend(String rangeType, int year, int month, int day, int hour) async {
    try {
      final uri = Uri.parse('$_baseUrl/predict').replace(queryParameters: {
        'range_type': rangeType,
        'y': year.toString(),
        'm': month.toString(),
        'd': day.toString(),
        'h': hour.toString(),
      });

      final response = await http.get(uri);

      if (response.statusCode == 200) {
        final decodedBody = utf8.decode(response.bodyBytes);
        final Map<String, dynamic> json = jsonDecode(decodedBody);
        return PredictResponse.fromJson(json);
      } else {
        throw Exception('Failed to predict trend: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  Future<AskResponse> askAnything(String question, BaziCalculationResponse userBazi) async {
    try {
      print('📡 开始网络请求: $_baseUrl/ask_anything');
      print('📝 请求问题: $question');
      print('👤 用户八字: ${userBazi.dayMaster}');
      
      final requestBody = {
        'question': question,
        'user_bazi': userBazi.toJson(),
      };
      
      print('📦 请求体: ${jsonEncode(requestBody)}');
      
      final startTime = DateTime.now();
      final response = await http.post(
        Uri.parse('$_baseUrl/ask_anything'),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
        body: jsonEncode(requestBody),
      ).timeout(
        const Duration(seconds: 45), // 增加超时时间
        onTimeout: () {
          throw Exception('请求超时（45秒）');
        },
      );
      
      final duration = DateTime.now().difference(startTime);
      print('⏱️ 请求耗时: ${duration.inMilliseconds}ms');
      print('📊 响应状态码: ${response.statusCode}');
      print('📄 响应头: ${response.headers}');
      
      if (response.statusCode == 200) {
        final decodedBody = utf8.decode(response.bodyBytes);
        print('📥 响应内容: $decodedBody');
        final Map<String, dynamic> json = jsonDecode(decodedBody);
        return AskResponse.fromJson(json);
      } else {
        print('❌ HTTP错误: ${response.statusCode}');
        print('📄 错误响应: ${response.body}');
        throw Exception('HTTP ${response.statusCode}: ${response.body}');
      }
    } catch (e, stackTrace) {
      print('💥 网络请求异常: $e');
      print('📋 错误堆栈: $stackTrace');
      throw Exception('网络请求失败: $e');
    }
  }

  Future<AiResponse> analyzeBazi(BaziCalculationResponse data) async {
    try {
      final response = await http.post(
        Uri.parse('$_baseUrl/analyze'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(data.toJson()),
      );

      if (response.statusCode == 201 || response.statusCode == 200) {
        final decodedBody = utf8.decode(response.bodyBytes);
        final Map<String, dynamic> json = jsonDecode(decodedBody);
        return AiResponse.fromJson(json);
      } else {
        throw Exception('Failed to analyze Bazi: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  Future<BaziResponse> fetchBazi() async {
    try {
      final response = await http.get(Uri.parse(_baseUrl));

      if (response.statusCode == 200) {
        // Handle UTF-8 decoding properly
        final decodedBody = utf8.decode(response.bodyBytes);
        final Map<String, dynamic> json = jsonDecode(decodedBody);
        return BaziResponse.fromJson(json);
      } else {
        throw Exception('Failed to load Bazi data: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  Future<BaziCalculationResponse> calculateBazi(
      int year, int month, int day, int hour, int minute, String gender, double? lat, double? lon) async {
    try {
      final queryParams = {
        'year': year.toString(),
        'month': month.toString(),
        'day': day.toString(),
        'hour': hour.toString(),
        'minute': minute.toString(),
        'gender': gender,
      };

      if (lat != null) queryParams['lat'] = lat.toString();
      if (lon != null) queryParams['lon'] = lon.toString();

      final uri = Uri.parse('$_baseUrl/calculate').replace(queryParameters: queryParams);

      final response = await http.get(uri);

      if (response.statusCode == 200) {
        final decodedBody = utf8.decode(response.bodyBytes);
        final Map<String, dynamic> json = jsonDecode(decodedBody);
        return BaziCalculationResponse.fromJson(json);
      } else {
        throw Exception('Failed to calculate Bazi: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }
}
