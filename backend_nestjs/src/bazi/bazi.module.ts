import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { HttpModule } from '@nestjs/axios';
import { BaziService } from './bazi.service';
import { BaziController } from './bazi.controller';
import { BaziRecord } from './bazi.entity';

@Module({
  imports: [
    HttpModule,
    TypeOrmModule.forFeature([BaziRecord])
  ],
  providers: [BaziService],
  controllers: [BaziController]
})
export class BaziModule {}
