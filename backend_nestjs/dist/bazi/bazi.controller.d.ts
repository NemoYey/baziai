import { BaziService } from './bazi.service';
export declare class BaziController {
    private readonly baziService;
    constructor(baziService: BaziService);
    getBaziData(): Promise<any>;
    calculate(year: number, month: number, day: number, hour: number, minute: number): Promise<any>;
    getHistory(): Promise<import("./bazi.entity").BaziRecord[]>;
    analyze(baziResult: any): Promise<any>;
    predict(rangeType: string, year: number, month: number, day: number, hour: number): Promise<any>;
    askAnything(payload: any): Promise<any>;
}
