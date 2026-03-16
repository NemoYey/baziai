import 'package:flutter/material.dart';
import 'package:rive/rive.dart' hide LinearGradient;
import 'package:flutter/services.dart';

class ElementalBackground extends StatefulWidget {
  final List<String> usefulGods;
  final int timeHour;

  const ElementalBackground({super.key, required this.usefulGods, this.timeHour = 12});

  @override
  State<ElementalBackground> createState() => _ElementalBackgroundState();
}

class _ElementalBackgroundState extends State<ElementalBackground> {
  Artboard? _riveArtboard;
  StateMachineController? _controller;
  SMIInput<double>? _elementInput;
  SMIInput<double>? _timeInput;
  SMIInput<double>? _themeInput;
  SMIInput<double>? _stateInput;

  @override
  void initState() {
    super.initState();
    _loadRiveFile();
  }

  @override
  void didUpdateWidget(ElementalBackground oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.usefulGods != oldWidget.usefulGods || widget.timeHour != oldWidget.timeHour) {
      _updateElementState();
    }
  }

  Future<void> _loadRiveFile() async {
    try {
      final data = await rootBundle.load('assets/rive/five_elements.riv');
      final file = RiveFile.import(data);
      final artboard = file.mainArtboard;
      var controller = StateMachineController.fromArtboard(artboard, 'State Machine 1');
      
      if (controller != null) {
        artboard.addController(controller);
        _elementInput = controller.findInput<double>('Element');
        _themeInput = controller.findInput<double>('Theme');
        _timeInput = controller.findInput<double>('Time');
        _stateInput = controller.findInput<double>('State');
      }
      
      setState(() {
        _riveArtboard = artboard;
      });
      
      _updateElementState();
    } catch (e) {
      print('Failed to load Rive file: $e');
      // If asset missing, we just don't show the animation (handled in build)
    }
  }

  void _updateElementState() {
    if (widget.usefulGods.isEmpty) return;

    // Map first useful god to a number
    // 0: Default, 1: Wood, 2: Fire, 3: Earth, 4: Metal, 5: Water
    double value = 0;
    String primaryGod = widget.usefulGods.first;

    if (primaryGod.contains('木')) value = 1;
    else if (primaryGod.contains('火')) value = 2;
    else if (primaryGod.contains('土')) value = 3;
    else if (primaryGod.contains('金')) value = 4;
    else if (primaryGod.contains('水')) value = 5;

    if (_elementInput != null) _elementInput!.value = value;
    if (_themeInput != null) _themeInput!.value = value;
    
    // Time Logic
    // If 'Time' input exists, pass the hour directly (0-23)
    if (_timeInput != null) {
      _timeInput!.value = widget.timeHour.toDouble();
    }
    
    // If 'State' input exists (Midnight vs Noon)
    // 0: Midnight (Night), 1: Noon (Day)
    // Simple logic: 6am to 6pm is Day (1), else Night (0)
    if (_stateInput != null) {
      bool isDay = widget.timeHour >= 6 && widget.timeHour < 18;
      _stateInput!.value = isDay ? 1 : 0;
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_riveArtboard != null) {
      return Rive(
        artboard: _riveArtboard!,
        fit: BoxFit.cover,
      );
    }

    // Fallback if Rive not loaded or failed
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: _getFallbackColors(),
        ),
      ),
    );
  }

  List<Color> _getFallbackColors() {
    if (widget.usefulGods.isEmpty) return [const Color(0xFFF7F3F0), const Color(0xFFE0E0E0)]; // Earth White base
    
    String primaryGod = widget.usefulGods.first;
    // 使用用户指定的五行建议色
    if (primaryGod.contains('木')) return [const Color(0xFF8BA989), const Color(0xFFF7F3F0)]; // Forest Edge
    if (primaryGod.contains('火')) return [const Color(0xFFD99B82), const Color(0xFFF7F3F0)]; // Sunset Glow
    if (primaryGod.contains('土')) return [const Color(0xFFB5A48B), const Color(0xFFF7F3F0)]; // Ochre
    if (primaryGod.contains('金')) return [const Color(0xFFC0C4C3), const Color(0xFFF7F3F0)]; // Dew Silver
    if (primaryGod.contains('水')) return [const Color(0xFF7A8C99), const Color(0xFFF7F3F0)]; // Zen Blue
    
    return [const Color(0xFFF7F3F0), const Color(0xFFFFFFFF)];
  }
}
