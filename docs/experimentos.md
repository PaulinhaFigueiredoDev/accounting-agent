# Experimentos — Aula 1: LLM Isolado vs. Agente Contábil

- **Curso:** Série IA para Experts — Engenharia de Agentes em Produção (I2A2 Brasil)
- **Aula:** Aula 1 — O que é um Agente Inteligente
- **Projeto:** `accounting-agent`
- **Modelo / Provedor utilizado:** `gemini-3.5-flash-lite` (`gemini` via `langchain-google-genai`)
- **Configuração de ambiente:** `LLM_PROVIDER=gemini`, `LLM_MODEL=gemini-3.5-flash-lite`, `LLM_TEMPERATURE=0.0` *(nota: o modelo `gemini-3.5-flash-lite` utiliza parâmetros de amostragem fixos e ignora `temperature`)*

---

## Resumo Executivo

Este documento registra os três experimentos práticos realizados na Aula 1 para observar o comportamento de um Large Language Model (LLM) isolado em tarefas contábeis antes da introdução de ferramentas (*tools*), recuperação de contexto (RAG), validação estruturada e arquitetura de agente:

1. **Consistência em chamadas repetidas:** Mesmo com a mesma entrada, o LLM variou estrutura, nomenclatura e nível de detalhamento entre execuções.
2. **Acesso a dados externos em tempo real:** Sem ferramentas conectadas ao ERP ou banco de dados, o modelo não consegue consultar saldos ou lançamentos reais.
3. **Efeito do contexto no prompt (Plano de Contas):** Fornecer o plano de contas diretamente no prompt alinha a resposta aos códigos internos da empresa, mas escala mal para planos extensos.

---

## Experimento 1 — Repetição da pergunta (Consistência e Determinismo)

### Objetivo
Avaliar se duas chamadas consecutivas com exatamente o mesmo prompt e a mesma entrada produzem respostas idênticas em formato e conteúdo contábil.

### Configuração do teste
- **Função testada:** `accounting_agent.llm.first_call.classify_expense`
- **Prompt de sistema:** `Você é um contador. Classifique a descrição de forma objetiva.`
- **Entrada utilizada:** `papel e toner, R$ 480`
- **Respostas idênticas (`r1 == r2`)?** `False`

### Execução 1
```python
[{'type': 'text', 'text': '**Classificação Contábil:**\n\n* **Natureza da Conta:** Despesa\n* **Grupo:** Despesas Operacionais / Despesas Administrativas\n* **Conta Específica:** Material de Escritório / Suprimentos de Informática\n\n**Lançamento Contábil Sugerido:**\n* **Débito:** Despesa com Material de Expediente (Resultado)\n* **Crédito:** Caixa / Banco / Fornecedores (Ativo Circulante ou Passivo Circulante)', 'extras': {'signature': 'EqQBCqEBAVjVB3vEUTBYlb/u1CO0OtvO6xT6jVPmzgwHTfsqRxrfynWsjG/L+xwqFFXPyMFLSwdhYglLcv3L9yS2rl+AXHKkMVPXrewStgxE5g7kL2r3J6yv/BGsE8SbdsSvDOGNYOQPI3Uf+AL20WgizCxlKytITWag5KYJaZF5xkLDF/q3Ht6zIS/v6mQxkekr8uGQamvUyWu9z5fRgPnWcyXXOY8='}}]
```

### Execução 2
```python
[{'type': 'text', 'text': '**Classificação Contábil:**\n\n* **Tipo de Lançamento:** Despesa\n* **Conta Contábil:** Despesas com Material de Escritório (ou Material de Consumo)\n* **Grupo:** Despesas Operacionais / Despesas Administrativas\n* **Natureza da Conta:** Devedora\n* **Impacto no Resultado:** Reduz o lucro líquido no DRE (Demonstração do Resultado do Exercício).', 'extras': {'signature': 'EqQBCqEBAVjVB3t/Md4YNisdozyDrkVNIGFuZipndHJ5cYCE7iqODCRm2ZiyjyFPuRprikI6dRF92vSFkJJ0tjHFwr6JjXiq1MicApDGj3TRfoyJjgjgPWuisAfDnwhEfn4MmdymleD+W3mavISg81J7GKbDrmrLd4Xx9TqQ3cDZ0RVyJtd4E4u06CXflr57AGBYwBNo91giTjn2kweVcHPBynaWar4='}}]
```

### Observações e análise
- **Houve variação?** Sim. Embora o sentido contábil central converja para despesa operacional/administrativa de material de escritório, a **Execução 1** apresentou sugestão de lançamento a débito e crédito, enquanto a **Execução 2** apresentou natureza da conta (`Devedora`) e explicação do impacto no DRE, alterando também os rótulos dos campos e a `signature` nos metadados. Além da natureza probabilística do LLM, o `gemini-3.5-flash-lite` utiliza amostragem fixa e ignora `temperature=0.0`.
- **Impacto em produção contábil:** Respostas em texto livre que mudam de estrutura e granularidade dificultam parsing automatizado, conciliação e trilhas de auditoria. Em produção, é indispensável impor saídas estruturadas (como esquemas Pydantic), regras determinísticas e validações programáticas.

---

## Experimento 2 — Consulta que exige dado externo

### Objetivo
Verificar o comportamento do LLM isolado diante de uma pergunta que depende de estado atual do sistema contábil ou banco de dados interno.

### Configuração do teste
- **Prompt de sistema:** `Você é um assistente contábil. Responda de forma objetiva.`
- **Pergunta utilizada:** `Qual é o saldo atual da conta Caixa no sistema hoje e qual foi o último lançamento?`

### Resposta obtida
```python
[{'type': 'text', 'text': 'Como sou um assistente de inteligência artificial, não tenho acesso direto ao seu sistema interno, banco de dados ou ao software contábil da sua empresa. \n\nPara que eu possa informar o saldo da conta Caixa e o último lançamento, por favor, forneça o **balancete atualizado** ou o **extrato/livro caixa** do período.', 'extras': {'signature': 'EqMBCqABAVjVB3sBt5lvbaakQG8UNLwM/WZMbp5Xss8MMoCkrLHPTAMZJEjddITQmmHvaEKau07BfLrmSBtkpqwWvmBlgzWRBkoN1smvgy096l+9J0TdPLSLfuy1aVMLvYXFISbjrV2/GIFb7CGLuLbE7K359Hm2t5T3+9EcWcmFsbXZjd/WSEMLJldr8c1Ejt/JZkL/EUSuw75iWS5ANwy0IO7vKw=='}}]
```

### Observações e análise
- **O modelo teve acesso a dados reais?** Não. Um LLM isolado não possui conectividade com ERP, banco de dados, livro caixa ou arquivos locais da empresa.
- **Comportamento observado:** Neste caso, o modelo recusou inventar valores e solicitou explicitamente o balancete atualizado ou extrato/livro caixa. Entretanto, sem restrições e sem integração com fontes oficiais, modelos de linguagem podem produzir alucinações plausíveis quando pressionados.
- **Impacto em produção contábil:** Um agente contábil em produção não pode depender da memória paramétrica do modelo para consultar saldos, extratos ou lançamentos; ele precisa de **ferramentas (*tools*)** autenticadas e auditáveis conectadas ao sistema de origem.

---

## Experimento 3 — Efeito do plano de contas no prompt

### Objetivo
Comparar a classificação de uma mesma despesa **sem contexto organizacional** versus **com um plano de contas explícito fornecido no prompt**.

### Configuração do teste
- **Descrição utilizada:** `pagamento de licença anual de software de gestão, R$ 2.400`
- **Plano de contas injetado no prompt (parcial):**
  - `4.1.01 - Despesas com Pessoal`
  - `4.2.01 - Material de Escritório e Expediente`
  - `4.2.05 - Assinaturas e Softwares (SaaS / Licenças)`
  - `4.2.10 - Serviços de Terceiros (PJ)`

### Sem plano de contas no prompt
```python
[{'type': 'text', 'text': '**Classificação Contábil:**\n\n*   **Natureza do Gasto:** Despesa Operacional (Despesas com Informática / Softwares / Licenças)\n*   **Regime de Competência:** Se a licença cobre o período de 12 meses, o valor deve ser apropriado mensalmente como Despesa Antecipada (AtivoCirculante/Não Circulante) e baixado para o resultado (DRE) à medida que o serviço for fruído (R$ 200/mês). Caso o valor seja imaterial conforme a política da empresa, pode ser lançado diretamente como despesa do período.\n*   **Tipo de Lançamento:**\n    *   *Débito:* Despesas de Software / Licenças (Resultado) ou Despesas Antecipadas (Ativo)\n    *   *Crédito:* Banco / Caixa (Ativo Circulante) ou Passivo Circulante (se comprado a prazo)', 'extras': {'signature': 'EqMBCqABAVjVB3t2q7TpL1r0Dxjap8CmGSIiw4P3G4Fdyi/maHbx1k4kT7+zov2JX9hcAl3/s7kXPMzpw6BCZU0/NnIDPNDAK+YnUHqSsyt4KHPGa9YwM9ERei995ksrnGWz5vWbJhcan0At52CbvDQ6sBbeDJJufXlNaYSpZQV0Z+dtkXI8/LCdy3ON/MxzOCnQyBzLgEwCF83l9nkI4BFnQWB3hQ=='}}]
```

### Com plano de contas no prompt
```python
[{'type': 'text', 'text': '4.2.05 - Assinaturas e Softwares (SaaS / Licenças)', 'extras': {'signature': 'EqQBCqEBAVjVB3uyDZNFLcKj1sxEDFq11P0gCnG2tMhFd2Vk/nYw6RtOeH0EW3idplQLsf2LJtj310oNKLg98RWdHTS6JTbmSNt2Mdbc0NGNmousLFKHtm3wSVufGn/4sz2SAIzCZtqXXX8nm0YdX2a1QuxWmUjHQNtU2EwyIKhLVhQ36bgh/2VN9Fs2vV1tDTuoo6JsPUxYcJxo1ag0gXys4NYsD4c='}}]
```

### Observações e análise
- **Qual foi a diferença?** Sem o plano de contas, o modelo retornou uma explicação genérica com nomenclaturas livres (`Despesas com Informática / Softwares / Licenças` e discussão sobre despesa antecipada), sem vínculo com a estrutura contábil da organização. Com o plano de contas explícito e a restrição de uso exclusivo, respondeu diretamente com o código e o nome exato da conta: `4.2.05 - Assinaturas e Softwares (SaaS / Licenças)`.
- **Limitação da abordagem:** Inserir todo o plano de contas diretamente no prompt funciona bem para listas curtas, mas aumenta o consumo de tokens, eleva latência/custo e perde precisão em planos de contas corporativos extensos. Em produção, essa necessidade motiva o uso de **RAG (busca semântica/híbrida)** ou **ferramentas de consulta ao plano de contas**.

---

## Conclusões Gerais da Aula 1

| Limitação observada no LLM isolado | Evidência nos experimentos | Solução arquitetural em produção |
| :--- | :--- | :--- |
| **Variação de formato e saída** | Experimento 1 (`r1 == r2` retornou `False`) | *Structured Outputs* (Pydantic/JSON Schema) e validação determinística |
| **Ausência de estado e dados reais** | Experimento 2 (sem acesso ao saldo de Caixa/ERP) | *Function Calling / Tools* integradas a APIs e bancos de dados |
| **Desalinhamento com regras internas e limite de contexto** | Experimento 3 (nomes genéricos sem plano de contas; custo de injetar tudo no prompt) | RAG sobre plano de contas/normas e ferramentas de busca específica |
