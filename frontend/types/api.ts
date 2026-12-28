export type FinancialProduct = {
  id: number;
  user_name: string;
  amount: number;
  months: number;
  salary: number;
  status: string;
  signed: string;
  signed_by: string | null;
};

export type ChatReply = {
  response: string;
  credit_id?: number;
};

export type ChatMessage = {
  id: number;
  author: "assistant" | "user";
  text: string;
  productId?: number;
};
