import { Entity, Column, PrimaryGeneratedColumn, CreateDateColumn } from 'typeorm';

@Entity()
export class BaziRecord {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  year: number;

  @Column()
  month: number;

  @Column()
  day: number;

  @Column()
  hour: number;

  @Column()
  minute: number;

  @Column()
  dayMaster: string;

  @Column()
  strength: string;

  @Column('simple-json', { nullable: true })
  usefulGod: string[];

  @Column('simple-json')
  baziJson: any;

  @CreateDateColumn()
  createdAt: Date;
}
