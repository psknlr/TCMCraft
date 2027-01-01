export interface Two { en: string; zh: string }
export interface Exam { id: string; how: Two; finding: Two }
export interface Act { id: string; name: Two; dose?: Two; response?: Two; harm?: Two }
export type Herb = [name: string, latin: string, grams: number];
export interface Rx { act: string; name: Two; dose: Two; herbs: Herb[] }
export interface CaseFacts {
  id: string; title: Two; who: "tan" | "lim" | "ong"; patient: { name: Two; age: number; sex: string; cm: number; kg: number; complaint: Two };
  first: { general?: Exam; tongue?: Exam; pulse?: Exam; back?: Exam; skin?: Exam };
  review: { phase: string; tongue?: Exam; pulse?: Exam; back?: Exam; skin?: Exam };
  photo?: { id: string; text: Two }; retake?: { id: string; text: Two };
  acts: Record<string, Act>; rx: Rx[]; disclaimer: Two;
}
