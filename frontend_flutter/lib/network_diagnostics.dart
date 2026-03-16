import 'dart:io';
import 'package:http/http.dart' as http;
import 'package:flutter/foundation.dart' show kIsWeb;

class NetworkDiagnostics {
  static String get baseUrl {
    if (kIsWeb) {
      return 'http://localhost:8001';
    } else if (Platform.isAndroid) {
      return 'http://10.0.2.2:8001';
    } else if (Platform.isIOS) {
      return 'http://localhost:8001';
    } else {
      return 'http://localhost:8001';
    }
  }

  static Future<Map<String, dynamic>> diagnoseConnection() async {
    final results = <String, dynamic>{};
    
    print('🔬 开始网络诊断...');
    print('🌐 目标地址: $baseUrl');
    
    // 1. 基础连接测试
    try {
      print('🧪 测试基础连接...');
      final uri = Uri.parse('$baseUrl/health');
      final response = await http.get(uri).timeout(
        const Duration(seconds: 10),
        onTimeout: () => throw Exception('连接超时'),
      );
      
      results['health_check'] = {
        'success': true,
        'status_code': response.statusCode,
        'response_time_ms': 0, // 简化处理
      };
      print('✅ 健康检查成功: ${response.statusCode}');
      
    } catch (e) {
      results['health_check'] = {
        'success': false,
        'error': e.toString(),
      };
      print('❌ 健康检查失败: $e');
    }
    
    // 2. DNS解析测试
    try {
      print('🧪 测试DNS解析...');
      final host = Uri.parse(baseUrl).host;
      final addresses = await InternetAddress.lookup(host);
      results['dns_lookup'] = {
        'success': true,
        'addresses': addresses.map((addr) => addr.address).toList(),
      };
      print('✅ DNS解析成功: ${addresses.first.address}');
    } catch (e) {
      results['dns_lookup'] = {
        'success': false,
        'error': e.toString(),
      };
      print('❌ DNS解析失败: $e');
    }
    
    // 3. 端口可达性测试
    try {
      print('🧪 测试端口可达性...');
      final uri = Uri.parse(baseUrl);
      final socket = await Socket.connect(uri.host, uri.port, timeout: Duration(seconds: 5));
      await socket.close();
      results['port_check'] = {
        'success': true,
      };
      print('✅ 端口可达性测试成功');
    } catch (e) {
      results['port_check'] = {
        'success': false,
        'error': e.toString(),
      };
      print('❌ 端口可达性测试失败: $e');
    }
    
    print('📊 诊断完成');
    return results;
  }
  
  static void printDiagnostics(Map<String, dynamic> diagnostics) {
    print('=' * 50);
    print('📋 网络诊断报告');
    print('=' * 50);
    
    diagnostics.forEach((key, value) {
      print('$key:');
      if (value is Map) {
        value.forEach((subKey, subValue) {
          print('  $subKey: $subValue');
        });
      } else {
        print('  $value');
      }
    });
    
    print('=' * 50);
  }
}