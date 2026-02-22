რას აკეთებს ეს პროექტი?

ეს არის ბანკის მარტივი ასისტენტი, რომელიც ბუნებრივი ენით დაწერილ მოთხოვნას გარდაქმნის სტრუქტურირებულ JSON პასუხად.

მაგალითად, მომხმარებელი წერს:

„SEPA გადარიცხვა 1200 EUR, standard პაკეტი“

სისტემა:

იგებს რას ითხოვს მომხმარებელი (LLM-ის დახმარებით)

საჭიროების შემთხვევაში იძახებს შიდა ფუნქციებს (tools)

აბრუნებს მკაცრად განსაზღვრულ JSON ფორმატში პასუხს

პროექტის მიზანია აჩვენოს:

LLM API ინტეგრაცია

Tool Calling მექანიზმი

Structured Output (JSON Schema)

Pydantic validation

Error handling + retry + rate limiting


გამოყენებული მოდელი

გამოყენებულია OpenAI-ის მოდელი:

gpt-4.1-mini

მოდელი გამოიყენება:

1.მომხმარებლის ტექსტის გააზრებისთვის
2.tool-ის გამოძახების გადაწყვეტილებისთვის
3.საბოლოო სტრუქტურირებული JSON-ის გენერაციისთვის

გამოყენებული თულები

მოდელს შეუძლია ორი ფუნქციის გამოძახება:

1. fee_calculator რომელიც ითვლის:

1.საკომისიოს (fee_amount)
2.მთლიან ჩამოჭრილ თანხას (total_debit)
3.სავარაუდო შესრულების დროს (eta)

ლოგიკა არის მარტივი და rule-based, დამოკიდებულია:
1.გადარიცხვის ტიპზე (local / sepa / international)
2.პაკეტზე (standard / premium)
3.თანხაზე

2. policy_lookup

აბრუნებს მოკლე საინფორმაციო ტექსტს კონკრეტული გადარიცხვის ტიპისთვის.
ეს წარმოადგენს სიმულირებულ ბანკის policy სისტემას.


როგორ მუშაობს სისტემა

1.მომხმარებელი წერს ტექსტს
2.LLM აანალიზებს მოთხოვნას
3.თუ საჭიროა, მოდელი იძახებს tool-ს
4.tool აბრუნებს შედეგს
5.საბოლოოდ LLM აბრუნებს მკაცრ JSON პასუხს
6.საბოლოო პასუხი იძულებით მიჰყვება წინასწარ განსაზღვრულ JSON Schema-ს.

Structured Output

საბოლოო პასუხი ყოველთვის აბრუნებს ამ ფორმატის JSON-ს:
transfer_type
amount
currency
plan
fee_amount
total_debit
eta
notes
customer_message
JSON Schema არის strict რეჟიმში, რაც ნიშნავს:

ყველა ველი სავალდებულოა

ზედმეტი ველები აკრძალულია

შემდეგ შედეგი მოწმდება Pydantic-ით, რაც გარანტიას იძლევა რომ სტრუქტურა სწორია.

ტექნიკური ნაწილი


პროექტში გამოყენებულლია:

API wrapper

Rate limiting

Retry მექანიზმი (exponential backoff)

Tool calling loop

Strict JSON Schema enforcement

Pydantic validation

მაგალითები
Input:
SEPA transfer of 1200 EUR, plan standard
Output:
{
  "transfer_type": "sepa",
  "amount": 1200.0,
  "currency": "EUR",
  "plan": "standard",
  "fee_amount": 6.0,
  "total_debit": 1206.0,
  "eta": "1-2 business days",
  "notes": [
    "SEPA transfers: usually 1–2 business days. Fees depend on plan and amount."
  ],
  "customer_message": "SEPA transfer fee is 6 EUR, total debit 1206 EUR, ETA 1-2 business days."
}




პროექტის საბოლოო მიზანი

ეს პროექტი აჩვენებს, როგორ შეიძლება:
LLM-ის გამოყენება რეალურ ბიზნეს სცენარში
Tool Calling-ის გამოყენება გადაწყვეტილებების მისაღებად
Structured Output-ის იძულებითი გენერაცია
მოდელის შედეგის პროგრამულად ვალიდაცია
პროექტი წარმოადგენს მარტივ, მაგრამ სრულ end-to-end LLM სისტემას