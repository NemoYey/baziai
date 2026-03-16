"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.BaziModule = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const axios_1 = require("@nestjs/axios");
const bazi_service_1 = require("./bazi.service");
const bazi_controller_1 = require("./bazi.controller");
const bazi_entity_1 = require("./bazi.entity");
let BaziModule = class BaziModule {
};
exports.BaziModule = BaziModule;
exports.BaziModule = BaziModule = __decorate([
    (0, common_1.Module)({
        imports: [
            axios_1.HttpModule,
            typeorm_1.TypeOrmModule.forFeature([bazi_entity_1.BaziRecord])
        ],
        providers: [bazi_service_1.BaziService],
        controllers: [bazi_controller_1.BaziController]
    })
], BaziModule);
//# sourceMappingURL=bazi.module.js.map