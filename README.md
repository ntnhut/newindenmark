# Danish Citizenship Test Practice

This open-source project helps candidates prepare for the **Danish Citizenship Test (Indfødsretsprøven)** by providing interactive quizzes based on the official *Teaching Material for Indfødsretsprøven – Danish society, Danish culture and history*.

🖥️ [Practice tests now!](https://dktests.readthedocs.io/index.html)


## 🎯 Project Goals

This project aims to:

- Convert the official test materials in PDF into **web-based quizzes**.
- Make the content accessible and easy to study.
- Help learners review incorrect answers by linking them to relevant sections of the official textbook.
- Provide open-source resources for teachers, students, and integration programs.


## 🧩 Technology Stack

- [Quizdown](https://github.com/bonartm/sphinxcontrib-quizdown) for quiz formatting (compatible with Sphinx).
- [Read the Docs](https://readthedocs.io) for hosting documentation and tests.
- [Sphinx](https://sphinx-doc.org) for building structured, searchable study materials.
- [Google Notebook LM](https://notebooklm.google/) for reading content from the PDFs and producing texts.
- **Git** and **GitHub** for versioning and hosting the repository.
- **Visual Studio Code** for editing the code.


## 🚀 How It Works

1. Extract questions and answers from the official test PDFs.  
2. Match correct answers using the official answer key.  
3. Generate quiz files in **Quizdown** format.  
4. Build and host them on [Read the Docs](https://dktests.readthedocs.io/index.html).

For the text-export workflow, use the reusable
[conversion skill](.agents/skills/convert-indfoedsretsproeven/SKILL.md) with
both the question paper and its official answer key.


## 💡 Sources of content

* [danskogproever.dk](https://danskogproever.dk/borger/indfoedsretsproeve-statsborgerskab/forberedelse-til-indfoedsretsproeven/)
* [Teaching Material for Indfødsretsprøven – Danish society, Danish culture and history (August 2026)](https://danskogproever.dk/media/natdfdrw/laeremateriale-til-indfoedsretsproeven.pdf)
* [Recent official citizenship test PDFs and answer keys](https://danskogproever.dk/borger/indfoedsretsproeve-statsborgerskab/forberedelse-til-indfoedsretsproeven/#accordion-tidligere-indfodsretsprover)
