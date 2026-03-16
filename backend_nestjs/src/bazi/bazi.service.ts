import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { HttpService } from '@nestjs/axios';
import { firstValueFrom } from 'rxjs';
import { BaziRecord } from './bazi.entity';

@Injectable()
export class BaziService {
  constructor(
    private readonly httpService: HttpService,
    @InjectRepository(BaziRecord)
    private readonly baziRepository: Repository<BaziRecord>,
  ) {}

  async getBazi() {
    try {
      // Call Python Microservice
      const response = await firstValueFrom(
        this.httpService.get('http://127.0.0.1:8001/')
      );
      return response.data;
    } catch (error) {
      console.error('Error calling Python service:', error.message);
      throw error;
    }
  }

  async calculateBazi(year: number, month: number, day: number, hour: number, minute: number) {
    try {
      const response = await firstValueFrom(
        this.httpService.get('http://127.0.0.1:8001/calculate', {
          params: { year, month, day, hour, minute },
        })
      );
      const data = response.data;

      // Save to SQLite
      if (data.status === 'success') {
        const record = new BaziRecord();
        record.year = year;
        record.month = month;
        record.day = day;
        record.hour = hour;
        record.minute = minute;
        record.dayMaster = data.day_master;
        record.strength = data.strength;
        record.usefulGod = data.useful_god;
        record.baziJson = data; // Store full JSON for future reference
        
        // Ensure entity repository is available before saving
        if (this.baziRepository) {
           await this.baziRepository.save(record);
        }
      }

      return data;
    } catch (error) {
      console.error('Error calling Python service /calculate:', error.message);
      throw error;
    }
  }

  async getHistory() {
    return this.baziRepository.find({
      order: { createdAt: 'DESC' },
      take: 20
    });
  }

  async analyzeBazi(baziResult: any) {
    try {
      const response = await firstValueFrom(
        this.httpService.post('http://127.0.0.1:8001/analyze', baziResult)
      );
      return response.data;
    } catch (error) {
      console.error('Error calling Python service /analyze:', error.message);
      throw error;
    }
  }

  async predictTrend(rangeType: string, year: number, month: number, day: number, hour: number) {
    try {
      const response = await firstValueFrom(
        this.httpService.get('http://127.0.0.1:8001/predict', {
          params: { 
            range_type: rangeType,
            y: year,
            m: month,
            d: day,
            h: hour
          },
        })
      );
      return response.data;
    } catch (error) {
      console.error('Error calling Python service /predict:', error.message);
      throw error;
    }
  }

  async askAnything(question: string, userBazi: any) {
    try {
      const response = await firstValueFrom(
        this.httpService.post('http://127.0.0.1:8001/ask_anything', {
          question,
          user_bazi: userBazi
        })
      );
      return response.data;
    } catch (error) {
      console.error('Error calling Python service /ask_anything:', error.message);
      throw error;
    }
  }
}