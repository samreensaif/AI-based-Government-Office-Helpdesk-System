# 🏛️ Government Office Helpdesk AI System

An AI-powered helpdesk assistant using OpenAI's Agent SDK to simulate a government office that processes service requests like CNIC (Nadra), Tax Portal, and License Portal services. It handles user identification, service token generation, and smart validation using guardrails.

---

## 📌 Features

- ✅ Identifies user type: `Government Employee` or `Aam Awam`
- 🧾 Generates service tokens with:
  - Token number
  - Wait time
  - Fee status (exempted or paid)
- 🚫 Validates input services (disallows unsupported services like `Health Portal`)
- 📜 Tax service responds in **Haiku** format (5-7-5 syllable structure)
- 🛡 Built-in input/output guardrails for safer interaction
- 🧠 Uses `gpt-4.1-mini` with OpenAI Agent SDK

---

## 🛠️ Technologies Used

- Python 3.11+
- [OpenAI Agents SDK](https://github.com/openai/agents)
- `pydantic` for input/output schema validation
- `dotenv` for environment configuration
- `rich` for terminal output formatting

---

## 🚦 How It Works

1. **User Input (CLI)**:
   - Choose identity (Govt Employee or Aam Awam)
   - Choose a service (Nadra, Tax, License)

2. **Input Guardrail**:
   - Ensures only supported services are allowed

3. **Main Agent**:
   - Determines user type via `identify_user` tool
   - Generates token via `generate_service_token` tool
   - Routes request to appropriate sub-agent:
     - `nadra_service`
     - `tax_portal_services` (Haiku-only responses)
     - `licence_portal_services`

4. **Output Guardrail**:
   - Validates if Haiku format is used where required

5. **Result**:
   - Displays token information or relevant error

---

## 📦 Token Generation Logic

| User Type          | Service               | Fee         | Wait Time        | Token Format    |
|--------------------|------------------------|-------------|------------------|------------------|
| Government Employee| Nadra / Tax / License | Exempted    | 5-10 minutes     | `GE-<Service>-####` |
| Aam Awam           | Nadra                 | $100        | 15-20 minutes    | `AA-Nadra-####`  |
| Aam Awam           | Tax                   | $150        | 20-30 minutes    | `AA-Tax-####`    |
| Aam Awam           | License               | $200        | 20-40 minutes    | `AA-License-####`|

---

## 🧪 Example

```bash
1. Choose your identity:
   [1] Government Employee
   [2] Aam Awam

2. Choose your service:
   [1] Nadra Service
   [2] Tax Portal Services
   [3] Licence Portal Services

✅ Output:
{
    "user_type": "Government Employee",
    "service_type": "Nadra_service",
    "wait_time": "5-10 minutes",
    "token_number": "GE-Nadra-4356",
    "fees_paid": "Exempted"
}

