მინი-RAG HR დოკუმენტებზე

სასწავლო პროექტი (კვირა 3: Embeddings და RAG). სისტემა პასუხობს კითხვებს სამ სინთეზურ HR დოკუმენტზე (შვებულება, ბენეფიტები, დისტანციური მუშაობა) და თუ პასუხი დოკუმენტებში არ არის, ამას აღიარებს.

როგორ მუშაობს
დოკუმენტები: .txt ფაილები იყოფა ფრაგმენტებად (აბზაცი = ერთი ფრაგმენტი).
ინდექსაცია: ფრაგმენტებისთვის იქმნება embedding-ები (Gemini, RETRIEVAL_DOCUMENT) და ინახება ChromaDB-ში source მეტამონაცემით.
ძებნა: კითხვა გადადის embedding-ში (RETRIEVAL_QUERY), ბაზიდან მოდის top-3 ფრაგმენტი მსგავსების მაჩვენებლით.
პასუხი: მოდელი პასუხობს მხოლოდ ამ ფრაგმენტების საფუძველზე და აბრუნებს Pydantic სქემას (found, answer, sources).
სტრუქტურა
.
├── mini_rag.py        # მთავარი სკრიპტი
├── vacation.txt       # შვებულების პოლიტიკა
├── benefits.txt       # ბენეფიტების პოლიტიკა
├── remote_work.txt    # დისტანციური მუშაობის პოლიტიკა
├── requirements.txt
└── .gitignore
გაშვება
1. ვირტუალური გარემო

Windows (PowerShell):

powershell
python -m venv venv
venv\Scripts\Activate.ps1

macOS / Linux:

bash
python3 -m venv venv
source venv/bin/activate
2. დამოკიდებულებები
bash
pip install -r requirements.txt
3. API გასაღები

Gemini API გასაღები მიიღე Google AI Studio-დან და დააყენე გარემოს ცვლადად (არ ჩაწერო კოდში და არ ატვირთო GitHub-ზე).

Windows (PowerShell):

powershell
$env:GEMINI_API_KEY = "შენი_გასაღები"

macOS / Linux:

bash
export GEMINI_API_KEY="შენი_გასაღები"
4. გაშვება
bash
python mini_rag.py
რას აჩვენებს შედეგი

თითოეული კითხვისთვის: top-3 ფრაგმენტი მსგავსების მაჩვენებლით, მოდელის პასუხი და წყაროები. ბოლოს ცხრილი, სადაც ჩანს, რამდენით განსხვავდება საუკეთესო ფრაგმენტის მსგავსება პასუხიან და უპასუხო კითხვებზე (მეხუთე კითხვა განზრახ უპასუხოა).

შენიშვნა

data/ საქაღალდე (ChromaDB) და venv/ არ ინახება რეპოზიტორიაში. ინდექსი ავტომატურად თავიდან აიგება გაშვებისას.