import 'package:flutter/material.dart';
import 'bazi_screen.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '息壤',
      theme: ThemeData(
        scaffoldBackgroundColor: const Color(0xFFF7F3F0), // Earth White
        cardTheme: const CardThemeData(
          color: Color(0xFFFFFFFF), // Void Grey
          elevation: 2,
          shadowColor: Color(0x1A000000),
        ),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF8BA989), // Forest Edge as default seed
          background: const Color(0xFFF7F3F0),
        ),
        textTheme: const TextTheme(
          bodyMedium: TextStyle(color: Color(0xFF3C3C3C)), // Ink Grey
          bodyLarge: TextStyle(color: Color(0xFF3C3C3C)),
          titleLarge: TextStyle(color: Color(0xFF3C3C3C), fontWeight: FontWeight.bold),
        ),
        useMaterial3: true,
      ),
      home: const BaziScreen(),
    );
  }
}
