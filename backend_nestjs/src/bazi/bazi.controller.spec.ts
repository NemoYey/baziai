import { Test, TestingModule } from '@nestjs/testing';
import { BaziController } from './bazi.controller';

describe('BaziController', () => {
  let controller: BaziController;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      controllers: [BaziController],
    }).compile();

    controller = module.get<BaziController>(BaziController);
  });

  it('should be defined', () => {
    expect(controller).toBeDefined();
  });
});
