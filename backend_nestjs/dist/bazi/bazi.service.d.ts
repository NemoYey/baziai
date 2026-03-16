import { Repository } from 'typeorm';
import { HttpService } from '@nestjs/axios';
import { BaziRecord } from './bazi.entity';
export declare class BaziService {
    private readonly httpService;
    private readonly baziRepository;
    constructor(httpService: HttpService, baziRepository: Repository<BaziRecord>);
    getBazi(): Promise<any>;
    calculateBazi(year: number, month: number, day: number, hour: number, minute: number): Promise<any>;
    getHistory(): Promise<BaziRecord[]>;
    analyzeBazi(baziResult: any): Promise<any>;
    predictTrend(rangeType: string, year: number, month: number, day: number, hour: number): Promise<any>;
    askAnything(question: string, userBazi: any): Promise<any>;
}
