import 'package:flutter/material.dart';
import 'bazi_model.dart';
import 'bazi_service.dart';
import 'widgets/elemental_background.dart';
import 'ui_debugger.dart'; // 导入调试工具
import 'network_diagnostics.dart'; // 导入网络诊断工具
import 'package:http/http.dart' as http; // 添加http导入
import 'dart:async'; // 添加异步库导入
import 'dart:math' as math; // 添加数学库导入

class BaziScreen extends StatefulWidget {
  const BaziScreen({super.key});

  @override
  State<BaziScreen> createState() => _BaziScreenState();
}

class _BaziScreenState extends State<BaziScreen> {
  final _service = BaziService();
  
  final _yearController = TextEditingController(text: DateTime.now().year.toString());
  final _monthController = TextEditingController(text: DateTime.now().month.toString());
  final _dayController = TextEditingController(text: DateTime.now().day.toString());
  final _hourController = TextEditingController(text: DateTime.now().hour.toString());
  final _minuteController = TextEditingController(text: '0');
  final _latController = TextEditingController();
  final _lonController = TextEditingController();
  String _gender = 'male';

  BaziCalculationResponse? _result;
  AiResponse? _aiReport;
  bool _loading = false;
  bool _aiLoading = false;
  String? _error;

  String _selectedRange = 'day';
  PredictResponse? _predictResult;
  bool _predictLoading = false;

  Future<void> _updatePredict(String range) async {
    setState(() {
      _selectedRange = range;
      _predictLoading = true;
    });

    try {
      if (_result != null) {
        final year = int.parse(_yearController.text);
        final month = int.parse(_monthController.text);
        final day = int.parse(_dayController.text);
        final hour = int.parse(_hourController.text);
        
        final response = await _service.predictTrend(range, year, month, day, hour);
        setState(() {
          _predictResult = response;
        });
      }
    } catch (e) {
      // Handle error silently or show snackbar
      print('Predict error: $e');
    } finally {
      setState(() {
        _predictLoading = false;
      });
    }
  }

  // 添加对话框关闭方法 - 改进版本
  void _closeLoadingDialog() {
    print('🔐 执行对话框关闭操作...');
    
    // 方法1: 尝试标准关闭
    try {
      if (context.mounted && Navigator.canPop(context)) {
        Navigator.pop(context);
        print('✅ 方法1成功: 标准Navigator.pop');
        return;
      }
    } catch (e) {
      print('⚠️ 方法1失败: $e');
    }
    
    // 方法2: 强制关闭所有对话框
    try {
      while (context.mounted && Navigator.canPop(context)) {
        Navigator.pop(context);
      }
      print('✅ 方法2成功: 强制关闭所有对话框');
      return;
    } catch (e) {
      print('⚠️ 方法2失败: $e');
    }
    
    // 方法3: 使用root navigator
    try {
      final rootNavigator = Navigator.of(context, rootNavigator: true);
      if (rootNavigator.canPop()) {
        rootNavigator.pop();
        print('✅ 方法3成功: Root navigator pop');
        return;
      }
    } catch (e) {
      print('⚠️ 方法3失败: $e');
    }
    
    // 方法4: 使用WidgetsBinding延迟执行作为最后手段
    try {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (context.mounted) {
          try {
            if (Navigator.canPop(context)) {
              Navigator.pop(context);
              print('✅ 方法4成功: WidgetsBinding延迟执行');
            }
          } catch (e) {
            print('⚠️ 方法4失败: $e');
          }
        }
      });
    } catch (e) {
      print('⚠️ 方法4注册失败: $e');
    }
    
    print('❌ 所有关闭方法都失败了');
  }

  Future<void> _askAnything() async {
    if (_result == null) return;

    final questionController = TextEditingController();
    
    await UIDebugger.safeShowDialog(
      context,
      (dialogContext) => AlertDialog(
        backgroundColor: const Color(0xFFF7F3F0).withOpacity(0.9),
        title: const Text('问问息壤'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('关于某事，能量给我的启示是什么？', style: TextStyle(fontSize: 12, color: Colors.grey)),
            const SizedBox(height: 10),
            TextField(
              controller: questionController,
              decoration: const InputDecoration(
                hintText: '例如：我该不该现在离职？',
                border: OutlineInputBorder(),
                filled: true,
                fillColor: Colors.white70,
              ),
              maxLines: 3,
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () {
              UIDebugger.debugNavigation(dialogContext, '用户取消提问');
              Navigator.pop(dialogContext);
            }, 
            child: const Text('取消')
          ),
          ElevatedButton(
            onPressed: () async {
              if (questionController.text.trim().isEmpty) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('请输入问题')),
                );
                return;
              }
              
              Navigator.pop(dialogContext);
              UIDebugger.debugNavigation(context, '关闭问题输入对话框');
              
              // 显示加载对话框 - 使用状态管理
              bool isLoading = true;
              print('🔄 准备显示加载对话框...');
              
              // 使用Completer来跟踪对话框状态
              final dialogCompleter = Completer<void>();
              
              // 显示加载对话框
              unawaited(showDialog(
                context: context,
                barrierDismissible: false,
                builder: (dialogContext) {
                  return WillPopScope(
                    onWillPop: () async {
                      print('↩️ 用户尝试关闭加载对话框');
                      isLoading = false;
                      return false; // 阻止用户关闭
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
                            const Text(
                              '息壤正在思考中...',
                              style: TextStyle(fontSize: 16),
                              textAlign: TextAlign.center,
                            ),
                            const SizedBox(height: 16),
                            TextButton(
                              onPressed: () {
                                print('❌ 用户手动取消加载');
                                isLoading = false;
                                if (Navigator.canPop(dialogContext)) {
                                  Navigator.pop(dialogContext);
                                }
                              },
                              child: const Text('取消', style: TextStyle(color: Colors.red)),
                            ),
                          ],
                        ),
                      ),
                    ),
                  );
                },
              ).then((_) {
                dialogCompleter.complete();
              }));
              
              print('✅ 加载对话框已显示');
              
              // 等待对话框显示完成
              await Future.delayed(const Duration(milliseconds: 100));
              
              // 检查是否已被用户取消
              if (!isLoading) {
                print('⚠️ 操作已被用户取消');
                return;
              }
              
              try {
                print('🔍 开始AI服务调用流程...');
                print('📝 用户问题: ${questionController.text.trim()}');
                print('👤 用户八字: ${_result!.dayMaster}');
                print('🌐 服务地址: ${_service.baseUrl}');
                
                // 添加简单的网络测试
                print('🧪 测试基础网络连接...');
                try {
                  final testUri = Uri.parse('${_service.baseUrl}/health');
                  print('📡 测试地址: $testUri');
                  final testResponse = await http.get(testUri).timeout(
                    const Duration(seconds: 5),
                    onTimeout: () {
                      print('⏰ 健康检查超时');
                      throw Exception('健康检查超时');
                    },
                  );
                  print('✅ 健康检查响应: ${testResponse.statusCode}');
                } catch (testError) {
                  print('⚠️ 健康检查失败: $testError');
                }
                
                print('🚀 发起正式AI请求...');
                final startTime = DateTime.now();
                
                // 添加请求体日志
                print('📦 请求体准备:');
                print('   问题: ${questionController.text.trim()}');
                print('   八字: ${_result!.toJson()}');
                
                final response = await _service.askAnything(
                  questionController.text.trim(), 
                  _result!
                );
                
                final duration = DateTime.now().difference(startTime);
                print('✅ AI服务调用成功!');
                print('⏱️ 请求耗时: ${duration.inMilliseconds}ms');
                print('📄 AI回答长度: ${response.answer.length} 字符');
                
                // 确保关闭加载对话框 - 使用专门的方法
                print('🔄 关闭加载对话框...');
                _closeLoadingDialog();
                
                // 等待UI更新
                await Future.delayed(const Duration(milliseconds: 300));
                
                // 显示结果
                if (mounted) {
                  print('📱 显示结果对话框...');
                  await showDialog(
                    context: context,
                    builder: (resultContext) => AlertDialog(
                      backgroundColor: const Color(0xFFF7F3F0).withOpacity(0.95),
                      title: const Text('息壤回复'),
                      content: SingleChildScrollView(
                        child: SelectableText(
                          response.answer,
                          style: const TextStyle(fontSize: 16, height: 1.5),
                          toolbarOptions: ToolbarOptions(
                            selectAll: true,
                            copy: true,
                          ),
                        ),
                      ),
                      actions: [
                        TextButton(
                          onPressed: () {
                            print('❌ 用户关闭结果对话框');
                            if (Navigator.canPop(resultContext)) {
                              Navigator.pop(resultContext);
                            }
                          },
                          child: const Text('关闭'),
                        ),
                      ],
                    ),
                  );
                  print('✅ 结果对话框已显示并关闭');
                }
              } catch (e, stackTrace) {
                print('❌ AI服务调用失败!');
                print('📝 错误信息: $e');
                print('📋 错误类型: ${e.runtimeType}');
                print('📄 错误详情: $stackTrace');
                
                // 确保关闭加载对话框 - 错误情况也要关闭
                print('🔄 强制关闭加载对话框(错误情况)...');
                _closeLoadingDialog();
                
                // 显示错误信息
                await Future.delayed(const Duration(milliseconds: 300));
                if (mounted) {
                  print('⚠️ 显示错误提示...');
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text('请求失败: $e'),
                      backgroundColor: Colors.red,
                      duration: const Duration(seconds: 4),
                    ),
                  );
                  print('✅ 错误提示已显示');
                }
              } finally {
                print('🏁 AI调用流程结束');
                isLoading = false; // 确保状态重置
              }
            },
            style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFFD4AF37), foregroundColor: Colors.white),
            child: const Text('发送'),
          ),
        ],
      ),
      '显示问问息壤对话框',
    );
  }

  Future<void> _calculate() async {
    setState(() {
      _loading = true;
      _error = null;
      _aiReport = null;
    });

    try {
      final year = int.parse(_yearController.text);
      final month = int.parse(_monthController.text);
      final day = int.parse(_dayController.text);
      final hour = int.parse(_hourController.text);
      final minute = int.parse(_minuteController.text);
      final lat = _latController.text.isNotEmpty ? double.tryParse(_latController.text) : null;
      final lon = _lonController.text.isNotEmpty ? double.tryParse(_lonController.text) : null;

      final result = await _service.calculateBazi(year, month, day, hour, minute, _gender, lat, lon);
      setState(() {
        _result = result;
      });
      // Calculate initial prediction (today)
      _updatePredict('day');
    } catch (e) {
      setState(() {
        _error = e.toString();
      });
    } finally {
      setState(() {
        _loading = false;
      });
    }
  }

  Future<void> _generateAIReport() async {
    if (_result == null) return;
    
    setState(() {
      _aiLoading = true;
      _error = null;
    });

    try {
      final report = await _service.analyzeBazi(_result!);
      setState(() {
        _aiReport = report;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
      });
    } finally {
      setState(() {
        _aiLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('息壤八字排盘'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      extendBodyBehindAppBar: true,
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          // Implement Ask BreathEarth functionality
          if (_result == null) {
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(content: Text('请先进行八字排盘')),
            );
            return;
          }
          
          // 调用统一的提问方法
          _askAnything();
        },
        backgroundColor: const Color(0xFFD4AF37), // 流沙金
        child: const Icon(Icons.chat_bubble_outline, color: Colors.white),
      ),
      body: Stack(
        children: [
          // Background Animation
          Positioned.fill(
            child: ElementalBackground(
              usefulGods: _result?.usefulGod ?? [],
              timeHour: DateTime.now().hour,
            ),
          ),
          
          // Content
          SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(16.0, 100.0, 16.0, 16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                _buildInputForm(),
                const SizedBox(height: 20),
                if (_loading) const Center(child: CircularProgressIndicator()),
                if (_error != null) 
                  Card(
                    color: Colors.red.shade50,
                    child: Padding(
                      padding: const EdgeInsets.all(16.0),
                      child: Text(_error!, style: const TextStyle(color: Colors.red)),
                    ),
                  ),
                if (_result != null) _buildResultView(_result!),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInputForm() {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Text('请输入公历出生日期', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(child: _buildTextField(_yearController, '年')),
                const SizedBox(width: 8),
                Expanded(child: _buildTextField(_monthController, '月')),
                const SizedBox(width: 8),
                Expanded(child: _buildTextField(_dayController, '日')),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(child: _buildTextField(_hourController, '时')),
                const SizedBox(width: 8),
                Expanded(child: _buildTextField(_minuteController, '分')),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                const Text('性别：', style: TextStyle(fontSize: 16)),
                Radio<String>(
                  value: 'male',
                  groupValue: _gender,
                  onChanged: (value) => setState(() => _gender = value!),
                ),
                const Text('男'),
                Radio<String>(
                  value: 'female',
                  groupValue: _gender,
                  onChanged: (value) => setState(() => _gender = value!),
                ),
                const Text('女'),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(child: _buildTextField(_latController, '纬度 (可选)')),
                const SizedBox(width: 8),
                Expanded(child: _buildTextField(_lonController, '经度 (可选)')),
              ],
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _calculate,
              style: ElevatedButton.styleFrom(
                minimumSize: const Size.fromHeight(50),
              ),
              child: const Text('开始排盘'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTextField(TextEditingController controller, String label) {
    return TextField(
      controller: controller,
      keyboardType: const TextInputType.numberWithOptions(decimal: true, signed: true),
      decoration: InputDecoration(
        labelText: label,
        border: const OutlineInputBorder(),
      ),
    );
  }

  Widget _buildLunarDetailTable(String lunarDateString) {
    // 假设 lunarDateString 包含用空格分隔的多个部分，例如：
    // "二〇二四年五月廿十 星期五 甲辰年 己巳月 癸亥日 丁巳时 纳音[长流水] 冲[猪] 煞[东] ..."
    // 我们尝试解析这些信息并分类展示
    
    // 简单的解析策略：按空格分割，然后根据关键词归类
    final parts = lunarDateString.split(' ');
    
    // 分类容器
    String dateInfo = '';
    String ganzhiInfo = '';
    String nayinInfo = '';
    String shenshaInfo = '';
    String otherInfo = '';

    for (var part in parts) {
      if (part.contains('年') || part.contains('月') || part.contains('日') || part.contains('时')) {
        if (part.contains('二〇') || part.contains('20')) {
          dateInfo += '$part ';
        } else {
          ganzhiInfo += '$part ';
        }
      } else if (part.contains('纳音')) {
        nayinInfo += '$part ';
      } else if (part.contains('冲') || part.contains('煞') || part.contains('吉神') || part.contains('凶煞') || part.contains('胎神') || part.contains('财神') || part.contains('喜神') || part.contains('福神')) {
        shenshaInfo += '$part ';
      } else if (part.contains('星期') || part.contains('座') || part.contains('宿')) {
        dateInfo += '$part ';
      } else {
        otherInfo += '$part ';
      }
    }

    return Table(
      border: TableBorder.all(color: Colors.grey.shade200),
      columnWidths: const {
        0: FixedColumnWidth(80),
        1: FlexColumnWidth(),
      },
      defaultVerticalAlignment: TableCellVerticalAlignment.middle,
      children: [
        _buildTableRow('日期', dateInfo.trim()),
        _buildTableRow('干支', ganzhiInfo.trim()),
        _buildTableRow('纳音', nayinInfo.trim()),
        _buildTableRow('神煞', shenshaInfo.trim()),
        if (otherInfo.trim().isNotEmpty) _buildTableRow('其他', otherInfo.trim()),
      ],
    );
  }

  TableRow _buildTableRow(String label, String content) {
    return TableRow(
      children: [
        Container(
          padding: const EdgeInsets.all(8.0),
          color: Colors.purple.shade50,
          child: Text(
            label,
            style: const TextStyle(fontWeight: FontWeight.bold, color: Colors.purple),
            textAlign: TextAlign.center,
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(8.0),
          child: Text(content, style: const TextStyle(fontSize: 14)),
        ),
      ],
    );
  }

  Widget _buildResultView(BaziCalculationResponse data) {
    return Column(
      children: [
        // 核心结论卡片
        Card(
          elevation: 4,
          margin: const EdgeInsets.symmetric(vertical: 10),
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    Column(
                      children: [
                        const Text('日主', style: TextStyle(fontSize: 14, color: Color(0xFF8E9794))), // Mist Grey
                        const SizedBox(height: 4),
                        Text(data.dayMaster, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Color(0xFF3C3C3C))), // Ink Grey
                      ],
                    ),
                    Container(width: 1, height: 40, color: Colors.grey.shade300),
                    Column(
                      children: [
                        const Text('格局', style: TextStyle(fontSize: 14, color: Color(0xFF8E9794))), // Mist Grey
                        const SizedBox(height: 4),
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                          decoration: BoxDecoration(
                            color: data.strength == '身强' ? const Color(0xFFD99B82).withOpacity(0.2) : const Color(0xFF7A8C99).withOpacity(0.2),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Text(
                            data.strength,
                            style: TextStyle(
                              color: data.strength == '身强' ? const Color(0xFFD99B82) : const Color(0xFF7A8C99),
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
                const Divider(height: 24),
                Column(
                  children: [
                    const Text('喜用神', style: TextStyle(fontSize: 14, color: Color(0xFF8E9794))), // Mist Grey
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      alignment: WrapAlignment.center,
                      children: data.usefulGod.map((god) {
                        Color chipColor = const Color(0xFF8BA989); // Default Wood
                        if (god.contains('火')) chipColor = const Color(0xFFD99B82);
                        if (god.contains('土')) chipColor = const Color(0xFFB5A48B);
                        if (god.contains('金')) chipColor = const Color(0xFFC0C4C3);
                        if (god.contains('水')) chipColor = const Color(0xFF7A8C99);
                        
                        return Chip(
                          label: Text(god),
                          backgroundColor: chipColor.withOpacity(0.2),
                          labelStyle: TextStyle(color: chipColor, fontWeight: FontWeight.bold),
                          visualDensity: VisualDensity.compact,
                          side: BorderSide.none,
                        );
                      }).toList(),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),

        // 历法详情（可折叠）
        Card(
          margin: const EdgeInsets.only(bottom: 10),
          child: ExpansionTile(
            title: const Text('详细历法信息', style: TextStyle(fontWeight: FontWeight.bold)),
            subtitle: Text(data.lunarDate.split(' ')[0], style: const TextStyle(color: Colors.grey)), 
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 8.0),
                child: _buildLunarDetailTable(data.lunarDate),
              ),
            ],
          ),
        ),
        
        // Bazi Pillars
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                const Text('八字排盘', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 10),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: [
                    _buildPillarItem('年柱', data.bazi.year, data.wuxing.year, data.diShi.year, data.hiddenStems.year),
                    _buildPillarItem('月柱', data.bazi.month, data.wuxing.month, data.diShi.month, data.hiddenStems.month),
                    _buildPillarItem('日柱', data.bazi.day, data.wuxing.day, data.diShi.day, data.hiddenStems.day),
                    _buildPillarItem('时柱', data.bazi.time, data.wuxing.time, data.diShi.time, data.hiddenStems.time),
                  ],
                ),
              ],
            ),
          ),
        ),

        // 五行分布
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              children: [
                const Text('五行分布', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 10),
                // 使用简单的进度条代替 Rive 能量球（暂时），因为 Rive 需要额外的资产文件
                Column(
                  children: data.wuxing.counts.entries.map((e) {
                    Color color;
                    if (e.key.contains('木')) color = const Color(0xFF8BA989);
                    else if (e.key.contains('火')) color = const Color(0xFFD99B82);
                    else if (e.key.contains('土')) color = const Color(0xFFB5A48B);
                    else if (e.key.contains('金')) color = const Color(0xFFC0C4C3);
                    else color = const Color(0xFF7A8C99); // 水

                    return Padding(
                      padding: const EdgeInsets.symmetric(vertical: 4.0),
                      child: Row(
                        children: [
                          SizedBox(width: 20, child: Text(e.key)),
                          Expanded(
                            child: LinearProgressIndicator(
                              value: e.value / 8.0, // 假设总数为8
                              backgroundColor: color.withOpacity(0.1),
                              color: color,
                              minHeight: 10,
                              borderRadius: BorderRadius.circular(5),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Text('${e.value}'),
                        ],
                      ),
                    );
                  }).toList(),
                ),
                if (data.wuxing.missing.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.only(top: 10),
                    child: Text('五行缺失：${data.wuxing.missing.join(", ")}', style: const TextStyle(color: Color(0xFFD99B82))),
                  ),
              ],
            ),
          ),
        ),

        // 能量气象站 (滑动条)
        const SizedBox(height: 16),
        _buildEnergyWeatherStation(),
        const SizedBox(height: 16),

        // AI Report Section
        if (_aiReport != null)
          _buildAiReportView(_aiReport!)
        else
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 20),
            child: _aiLoading 
              ? const Center(child: CircularProgressIndicator())
              : ElevatedButton.icon(
                  onPressed: _generateAIReport,
                  icon: const Icon(Icons.psychology),
                  label: const Text('生成 AI 疗愈报告'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.purple,
                    foregroundColor: Colors.white,
                    minimumSize: const Size.fromHeight(50),
                  ),
                ),
          ),
      ],
    );
  }

  Widget _buildEnergyWeatherStation() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Text('能量气象站', style: TextStyle(fontWeight: FontWeight.bold)),
            const SizedBox(height: 16),
            SizedBox(
              height: 50,
              child: ListView(
                scrollDirection: Axis.horizontal,
                children: [
                  _buildEnergyTab('本日', 'day'),
                  _buildEnergyTab('本周', 'week'),
                  _buildEnergyTab('本月', 'month'),
                  _buildEnergyTab('本年', 'year'),
                ],
              ),
            ),
            const SizedBox(height: 16),
            AnimatedSwitcher(
              duration: const Duration(milliseconds: 500),
              transitionBuilder: (Widget child, Animation<double> animation) {
                return RotationTransition(
                  turns: child.key == const ValueKey('front') 
                      ? Tween<double>(begin: 1, end: 1).animate(animation) 
                      : Tween<double>(begin: 0.75, end: 1).animate(animation),
                  child: FadeTransition(opacity: animation, child: child),
                );
              },
              child: _predictLoading 
                  ? const Padding(
                      padding: EdgeInsets.all(20.0),
                      child: CircularProgressIndicator(),
                    )
                  : Container(
                      key: ValueKey(_predictResult?.aiAdvice ?? 'empty'),
                      width: double.infinity,
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: const Color(0xFFF7F3F0),
                        borderRadius: BorderRadius.circular(8),
                        border: Border.all(color: const Color(0xFFD4AF37).withOpacity(0.3)),
                      ),
                      child: Column(
                        children: [
                          if (_predictResult != null)
                            SelectableText(
                              _predictResult!.targetEnergy,
                              style: const TextStyle(fontWeight: FontWeight.bold, color: const Color(0xFFD4AF37)),
                              toolbarOptions: ToolbarOptions(
                                selectAll: true,
                                copy: true,
                              ),
                            ),
                          const SizedBox(height: 8),
                          SelectableText(
                            _predictResult?.aiAdvice ?? '点击上方时间轴查看运势推演',
                            style: const TextStyle(fontStyle: FontStyle.italic, height: 1.5),
                            textAlign: TextAlign.center,
                            toolbarOptions: ToolbarOptions(
                              selectAll: true,
                              copy: true,
                            ),
                          ),
                        ],
                      ),
                    ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildEnergyTab(String label, String rangeKey) {
    bool isSelected = _selectedRange == rangeKey;
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8.0),
      child: GestureDetector(
        onTap: () => _updatePredict(rangeKey),
        child: Chip(
          label: Text(label),
          backgroundColor: isSelected ? const Color(0xFFD4AF37).withOpacity(0.2) : Colors.transparent,
          side: isSelected ? const BorderSide(color: Color(0xFFD4AF37)) : null,
          labelStyle: TextStyle(
            color: isSelected ? const Color(0xFFD4AF37) : Colors.grey,
            fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
          ),
        ),
      ),
    );
  }

  Widget _buildAiReportView(AiResponse report) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (report.safetyAlert)
          Card(
            color: Colors.red.shade50,
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Row(
                children: [
                  const Icon(Icons.warning, color: Colors.red),
                  const SizedBox(width: 16),
                  Expanded(
                    child: SelectableText(
                      '如果您感到不知所措，请寻求专业帮助。',
                      style: const TextStyle(color: Colors.red, fontWeight: FontWeight.bold),
                      toolbarOptions: ToolbarOptions(
                        selectAll: true,
                        copy: true,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
          
        Card(
          color: Colors.purple.shade50,
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('🔮 太乙 AI疗愈报告', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                const SizedBox(height: 10),
                SelectableText(
                  report.responseText,
                  style: const TextStyle(height: 1.5),
                  toolbarOptions: ToolbarOptions(
                    selectAll: true,
                    copy: true,
                  ),
                ),
                const SizedBox(height: 10),
                Wrap(
                  spacing: 8,
                  children: [
                    Chip(label: SelectableText('情绪标签：${report.metaData.moodTag}'), backgroundColor: Colors.white),
                    Chip(label: SelectableText('建议主题：${report.metaData.suggestedTheme}'), backgroundColor: Colors.white),
                  ],
                ),
              ],
            ),
          ),
        ),

        Card(
          color: Colors.blue.shade50,
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SelectableText(
                  '行动卡片：${report.actionCard.title}',
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                  toolbarOptions: ToolbarOptions(
                    selectAll: true,
                    copy: true,
                  ),
                ),
                const SizedBox(height: 8),
                SelectableText(
                  report.actionCard.description,
                  style: const TextStyle(height: 1.5),
                  toolbarOptions: ToolbarOptions(
                    selectAll: true,
                    copy: true,
                  ),
                ),
                const SizedBox(height: 8),
                Chip(label: SelectableText(report.actionCard.type), backgroundColor: Colors.white),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildPillarItem(String title, String bazi, String wuxing, String diShi, List<String> hidden) {
    return Column(
      children: [
        Text(title, style: const TextStyle(color: Colors.grey)),
        const SizedBox(height: 4),
        Text(bazi, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
        Text(wuxing, style: const TextStyle(fontSize: 12)),
        Text(diShi, style: const TextStyle(fontSize: 12, color: Colors.blue)),
        Text('(${hidden.join(",")})', style: const TextStyle(fontSize: 10, color: Colors.grey)),
      ],
    );
  }
}
