"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (this && this.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};
var __param = (this && this.__param) || function (paramIndex, decorator) {
    return function (target, key) { decorator(target, key, paramIndex); }
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.BaziService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
const axios_1 = require("@nestjs/axios");
const rxjs_1 = require("rxjs");
const bazi_entity_1 = require("./bazi.entity");
let BaziService = class BaziService {
    httpService;
    baziRepository;
    constructor(httpService, baziRepository) {
        this.httpService = httpService;
        this.baziRepository = baziRepository;
    }
    async getBazi() {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.get('http://127.0.0.1:8001/'));
            return response.data;
        }
        catch (error) {
            console.error('Error calling Python service:', error.message);
            throw error;
        }
    }
    async calculateBazi(year, month, day, hour, minute) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.get('http://127.0.0.1:8001/calculate', {
                params: { year, month, day, hour, minute },
            }));
            const data = response.data;
            if (data.status === 'success') {
                const record = new bazi_entity_1.BaziRecord();
                record.year = year;
                record.month = month;
                record.day = day;
                record.hour = hour;
                record.minute = minute;
                record.dayMaster = data.day_master;
                record.strength = data.strength;
                record.usefulGod = data.useful_god;
                record.baziJson = data;
                if (this.baziRepository) {
                    await this.baziRepository.save(record);
                }
            }
            return data;
        }
        catch (error) {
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
    async analyzeBazi(baziResult) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post('http://127.0.0.1:8001/analyze', baziResult));
            return response.data;
        }
        catch (error) {
            console.error('Error calling Python service /analyze:', error.message);
            throw error;
        }
    }
    async predictTrend(rangeType, year, month, day, hour) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.get('http://127.0.0.1:8001/predict', {
                params: {
                    range_type: rangeType,
                    y: year,
                    m: month,
                    d: day,
                    h: hour
                },
            }));
            return response.data;
        }
        catch (error) {
            console.error('Error calling Python service /predict:', error.message);
            throw error;
        }
    }
    async askAnything(question, userBazi) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post('http://127.0.0.1:8001/ask_anything', {
                question,
                user_bazi: userBazi
            }));
            return response.data;
        }
        catch (error) {
            console.error('Error calling Python service /ask_anything:', error.message);
            throw error;
        }
    }
};
exports.BaziService = BaziService;
exports.BaziService = BaziService = __decorate([
    (0, common_1.Injectable)(),
    __param(1, (0, typeorm_1.InjectRepository)(bazi_entity_1.BaziRecord)),
    __metadata("design:paramtypes", [axios_1.HttpService,
        typeorm_2.Repository])
], BaziService);
//# sourceMappingURL=bazi.service.js.map