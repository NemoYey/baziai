import 'package:flutter/material.dart';

/// UI调试工具类
class UIDebugger {
  /// 调试导航状态
  static void debugNavigation(BuildContext context, String action) {
    print('🧭 导航调试 [$action]');
    print('   Context mounted: ${context.mounted}');
    print('   Can pop: ${Navigator.canPop(context)}');
    print('   Route stack depth: ${ModalRoute.of(context)?.toString()}');
  }
  
  /// 安全地关闭对话框
  static Future<void> safePopDialog(BuildContext context, [String? debugInfo]) async {
    if (debugInfo != null) {
      print('🔄 尝试关闭对话框: $debugInfo');
    }
    
    if (context.mounted && Navigator.canPop(context)) {
      try {
        Navigator.pop(context);
        print('✅ 对话框关闭成功');
      } catch (e) {
        print('❌ 关闭对话框失败: $e');
      }
    } else {
      print('⚠️ 无法关闭对话框 - context未挂载或无可pop路由');
    }
  }
  
  /// 安全地显示对话框
  static Future<T?> safeShowDialog<T>(
    BuildContext context, 
    Widget Function(BuildContext) builder,
    String debugInfo
  ) async {
    print('📱 尝试显示对话框: $debugInfo');
    
    if (!context.mounted) {
      print('❌ Context未挂载，无法显示对话框');
      return null;
    }
    
    try {
      final result = await showDialog<T>(
        context: context,
        barrierDismissible: true,
        builder: builder,
      );
      print('✅ 对话框显示成功');
      return result;
    } catch (e) {
      print('❌ 显示对话框失败: $e');
      return null;
    }
  }
  
  /// 显示调试信息的SnackBar
  static void showDebugSnackBar(BuildContext context, String message) {
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('[DEBUG] $message'),
          backgroundColor: Colors.blue,
          duration: const Duration(seconds: 2),
        ),
      );
    }
  }
  
  /// 记录widget生命周期状态
  static void logWidgetState(String widgetName, bool mounted) {
    print('📱 Widget状态 [$widgetName]: ${mounted ? "已挂载" : "已卸载"}');
  }
}

/// 调试用的加载指示器对话框
class DebugLoadingDialog extends StatelessWidget {
  final String message;
  final VoidCallback? onCancel;
  
  const DebugLoadingDialog({
    super.key,
    required this.message,
    this.onCancel,
  });
  
  @override
  Widget build(BuildContext context) {
    return WillPopScope(
      onWillPop: () async {
        onCancel?.call();
        return true;
      },
      child: Dialog(
        backgroundColor: Colors.white.withOpacity(0.95),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const CircularProgressIndicator(),
              const SizedBox(height: 16),
              Text(
                message,
                style: const TextStyle(fontSize: 16),
                textAlign: TextAlign.center,
              ),
              if (onCancel != null) ...[
                const SizedBox(height: 16),
                TextButton(
                  onPressed: onCancel,
                  child: const Text('取消', style: TextStyle(color: Colors.red)),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}