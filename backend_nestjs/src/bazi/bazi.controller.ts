import { Controller, Get, Post, Query, Body } from '@nestjs/common';
import { BaziService } from './bazi.service';

@Controller('bazi')
export class BaziController {
  constructor(private readonly baziService: BaziService) {}

  @Get()
  async getBaziData() {
    return this.baziService.getBazi();
  }

  @Get('calculate')
  async calculate(
    @Query('year') year: number,
    @Query('month') month: number,
    @Query('day') day: number,
    @Query('hour') hour: number,
    @Query('minute') minute: number,
  ) {
    return this.baziService.calculateBazi(year, month, day, hour, minute);
  }

  @Get('history')
  async getHistory() {
    return this.baziService.getHistory();
  }

  @Post('analyze')
  async analyze(@Body() baziResult: any) {
    return this.baziService.analyzeBazi(baziResult);
  }

  @Get('predict')
  async predict(
    @Query('range_type') rangeType: string,
    @Query('y') year: number,
    @Query('m') month: number,
    @Query('d') day: number,
    @Query('h') hour: number,
  ) {
    return this.baziService.predictTrend(rangeType, year, month, day, hour);
  }

  @Post('ask_anything')
  async askAnything(@Body() payload: any) {
    const { question, user_bazi } = payload;
    return this.baziService.askAnything(question, user_bazi);
  }
}