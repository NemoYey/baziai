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
exports.BaziController = void 0;
const common_1 = require("@nestjs/common");
const bazi_service_1 = require("./bazi.service");
let BaziController = class BaziController {
    baziService;
    constructor(baziService) {
        this.baziService = baziService;
    }
    async getBaziData() {
        return this.baziService.getBazi();
    }
    async calculate(year, month, day, hour, minute) {
        return this.baziService.calculateBazi(year, month, day, hour, minute);
    }
    async getHistory() {
        return this.baziService.getHistory();
    }
    async analyze(baziResult) {
        return this.baziService.analyzeBazi(baziResult);
    }
    async predict(rangeType, year, month, day, hour) {
        return this.baziService.predictTrend(rangeType, year, month, day, hour);
    }
    async askAnything(payload) {
        const { question, user_bazi } = payload;
        return this.baziService.askAnything(question, user_bazi);
    }
};
exports.BaziController = BaziController;
__decorate([
    (0, common_1.Get)(),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], BaziController.prototype, "getBaziData", null);
__decorate([
    (0, common_1.Get)('calculate'),
    __param(0, (0, common_1.Query)('year')),
    __param(1, (0, common_1.Query)('month')),
    __param(2, (0, common_1.Query)('day')),
    __param(3, (0, common_1.Query)('hour')),
    __param(4, (0, common_1.Query)('minute')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [Number, Number, Number, Number, Number]),
    __metadata("design:returntype", Promise)
], BaziController.prototype, "calculate", null);
__decorate([
    (0, common_1.Get)('history'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], BaziController.prototype, "getHistory", null);
__decorate([
    (0, common_1.Post)('analyze'),
    __param(0, (0, common_1.Body)()),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [Object]),
    __metadata("design:returntype", Promise)
], BaziController.prototype, "analyze", null);
__decorate([
    (0, common_1.Get)('predict'),
    __param(0, (0, common_1.Query)('range_type')),
    __param(1, (0, common_1.Query)('y')),
    __param(2, (0, common_1.Query)('m')),
    __param(3, (0, common_1.Query)('d')),
    __param(4, (0, common_1.Query)('h')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, Number, Number, Number, Number]),
    __metadata("design:returntype", Promise)
], BaziController.prototype, "predict", null);
__decorate([
    (0, common_1.Post)('ask_anything'),
    __param(0, (0, common_1.Body)()),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [Object]),
    __metadata("design:returntype", Promise)
], BaziController.prototype, "askAnything", null);
exports.BaziController = BaziController = __decorate([
    (0, common_1.Controller)('bazi'),
    __metadata("design:paramtypes", [bazi_service_1.BaziService])
], BaziController);
//# sourceMappingURL=bazi.controller.js.map