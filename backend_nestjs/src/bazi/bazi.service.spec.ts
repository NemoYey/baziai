import { Test, TestingModule } from '@nestjs/testing';
import { BaziService } from './bazi.service';

describe('BaziService', () => {
  let service: BaziService;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [BaziService],
    }).compile();

    service = module.get<BaziService>(BaziService);
  });

  it('should be defined', () => {
    expect(service).toBeDefined();
  });
});
