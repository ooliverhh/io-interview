# IO WRITTEN AND INTERVIEW PLATFORM V6


# ============================================================
# IO 筆試及面試練習室
# PRODUCT CONFIGURATION
# VERSION 4.0
# ============================================================

INTERVIEW = "interview"

WRITTEN = "written"


# ============================================================
# PRODUCT PRICES
# Amounts are stored in Hong Kong cents.
# ============================================================

INTERVIEW_PRICE = 45000

WRITTEN_PRICE = 20000

PRICE = INTERVIEW_PRICE


# ============================================================
# PRODUCT INFORMATION
# ============================================================

PRODUCTS = {

    INTERVIEW: {

        "name": "IO 無限次模擬面試",

        "short": "模擬面試",

        "short_name": "模擬面試",

        "price": INTERVIEW_PRICE,

        "amount": INTERVIEW_PRICE,

        "destination": "/",

        "home": "/",

        "icon": "🎤",

        "color": "#10665c",

        "description": (
            "完整模擬面試、隨機抽題、"
            "參考答案、思考框架及無限次練習。"
        ),

        "features": [
            "六大面試範疇",
            "28分鐘完整模擬面試",
            "每次隨機抽取9條題目",
            "廣東話、英文及普通話練習",
            "詳細參考答案",
            "作答思考框架",
            "延伸追問",
            "錄音及文字作答",
            "管理員評分功能",
            "無限次重新抽題",
        ],
    },

    WRITTEN: {

        "name": "IO 模擬筆試套裝",

        "short": "模擬筆試",

        "short_name": "模擬筆試",

        "price": WRITTEN_PRICE,

        "amount": WRITTEN_PRICE,

        "destination": "/written",

        "home": "/written",

        "icon": "📝",

        "color": "#285ea8",

        "description": (
            "兩套完整模擬筆試、10份試卷、"
            "180條選擇題及4條中英文寫作題。"
        ),

        "features": [
            "Mock Examination Set A",
            "Mock Examination Set B",
            "合共10份獨立試卷",
            "英文運用60題",
            "中文運用60題",
            "能力傾向測試60題",
            "中文寫作2題",
            "英文寫作2題",
            "選擇題自動批改",
            "答案解釋及寫作框架",
            "個人成績紀錄",
            "無限次重新練習",
        ],
    },

}


# ============================================================
# PRODUCT HELPERS
# ============================================================

def get_product(key):

    if key not in PRODUCTS:

        raise ValueError(
            "Unknown product: " + str(key)
        )

    return PRODUCTS[key]


def get_product_price(key):

    return get_product(key)["price"]


def get_product_name(key):

    return get_product(key)["name"]


def format_price(key):

    amount = get_product_price(key)

    return "HK$" + format(amount / 100, ",.2f")


# ============================================================
# DATABASE MIGRATION
# ============================================================

def initialize_products(conn):

    with conn:

        conn.execute("BEGIN IMMEDIATE")

        for table in ("orders", "payment_proofs"):

            columns = {

                row[1]

                for row in conn.execute(
                    "PRAGMA table_info(" + table + ")"
                )

            }

            if not columns:

                raise RuntimeError(
                    "Required database table missing: "
                    + table
                )

            if "product" not in columns:

                conn.execute(
                    "ALTER TABLE "
                    + table
                    + " ADD COLUMN product TEXT "
                    + "NOT NULL DEFAULT 'interview'"
                )

                print(
                    "[DATABASE] Added product column to "
                    + table,
                    flush=True
                )

            conn.execute(
                "UPDATE "
                + table
                + " SET product='interview' "
                + "WHERE product IS NULL OR product=''"
            )

        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            product_order_lookup

            ON orders(uid, product, paid)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            product_proof_lookup

            ON payment_proofs(uid, product, status)
        """)

    print(
        "[PRODUCTS] Database migration completed.",
        flush=True
    )

    print(
        "[PRODUCTS] Interview: HK$450.00",
        flush=True
    )

    print(
        "[PRODUCTS] Written examination: HK$200.00",
        flush=True
    )


# ============================================================
# PRODUCT VALIDATION
# ============================================================

def validate_products():

    if len(PRODUCTS) != 2:

        raise ValueError(
            "Expected two products."
        )

    if PRODUCTS[INTERVIEW]["price"] != 45000:

        raise ValueError(
            "Incorrect interview price."
        )

    if PRODUCTS[WRITTEN]["price"] != 20000:

        raise ValueError(
            "Incorrect written examination price."
        )

    for key, item in PRODUCTS.items():

        if not item["name"]:

            raise ValueError(
                "Missing product name: " + key
            )

        if item["price"] <= 0:

            raise ValueError(
                "Invalid product price: " + key
            )

        if not item["destination"].startswith("/"):

            raise ValueError(
                "Invalid product destination: " + key
            )

    return True


validate_products()


# ============================================================
# TERMINAL TEST
# ============================================================




# ============================================================
# IO WRITTEN EXAMINATION QUESTION BANK
# CLEAN VERSION 4.1
# ============================================================

import hashlib
import random


# ============================================================
# QUESTION BUILDER
# ============================================================

def questions(raw):

    result = []

    for line in raw.strip().splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        parts = [part.strip() for part in line.split("|")]

        if len(parts) != 6:
            raise ValueError(
                "Invalid question format: " + line
            )

        question, correct, b, c, d, explanation = parts

        options = [correct, b, c, d]

        if len(set(options)) != 4:
            raise ValueError(
                "Duplicate options: " + question
            )

        if not all(parts):
            raise ValueError(
                "Empty question field: " + question
            )

        seed = int(
            hashlib.sha256(
                question.encode("utf-8")
            ).hexdigest(),
            16
        )

        rng = random.Random(seed)

        rng.shuffle(options)

        result.append({
            "question": question,
            "options": options,
            "correct": options.index(correct),
            "explanation": explanation,
        })

    return result


# ============================================================
# A1 — USE OF ENGLISH
# ============================================================

A_EN_PASSAGE = """
In recent years, the Government has increasingly emphasised the importance
of evidence-based policy-making. One mechanism that has attracted particular
attention is the regulatory impact assessment (RIA), a structured process for
evaluating the likely consequences of proposed legislation before it is
enacted. Proponents argue that RIA enhances transparency, reduces unintended
consequences and improves the quality of regulation. Critics, however,
contend that the process can become a bureaucratic formality, particularly
when assessments are conducted under severe time constraints or when
political considerations override technical findings.

A comprehensive RIA typically requires officials to identify the problem
being addressed, articulate the objectives of the proposal, compare
alternative options, assess costs and benefits, and outline arrangements for
monitoring and evaluation. The exercise is intended to compel policymakers
to consider whether regulation is genuinely necessary, rather than assuming
that legislative intervention is the default response. In jurisdictions where
RIA has been implemented rigorously, it has sometimes revealed that
lighter-touch alternatives — such as voluntary codes or public education —
could achieve comparable outcomes at lower cost.

Nevertheless, the effectiveness of RIA depends heavily on institutional
capacity and political will. Where assessment units are understaffed or lack
access to reliable data, the resulting analyses may be superficial.
Furthermore, if assessments are commissioned only after a policy direction
has been decided, their capacity to influence outcomes is severely limited.
Some observers therefore advocate embedding RIA requirements in the earliest
stages of policy development, alongside independent quality assurance and
public disclosure of methodology and findings.

Perhaps the most significant lesson is that RIA should not be regarded as a
mere compliance exercise. Its value lies in fostering a disciplined habit of
asking difficult questions: what evidence supports the proposed intervention,
who bears the costs, and how will success be measured. A government that
treats such questions seriously is likely to produce better regulation, and
to command greater public confidence in the decisions it makes.
"""


A_EN = questions("""
What is the main purpose of the passage?|To evaluate the strengths and limitations of regulatory impact assessment|To argue that all regulation should be abolished|To describe the history of the civil service|To promote the use of voluntary codes over legislation|The passage examines both the rationale for RIA and its limitations.
What does the passage identify as the primary function of a regulatory impact assessment?|To evaluate the likely consequences of proposed legislation before enactment|To replace the legislature in drafting laws|To increase the number of regulations|To eliminate public consultation|The first paragraph defines RIA as a structured process for evaluating consequences before enactment.
According to proponents, which of the following is a benefit of RIA?|It enhances transparency and improves regulatory quality|It guarantees that no regulation will ever be challenged|It removes the need for parliamentary scrutiny|It eliminates all administrative costs|The passage states that proponents argue RIA enhances transparency, reduces unintended consequences and improves quality.
What do critics contend about RIA?|It may become a bureaucratic formality under time pressure|It is always too expensive to conduct|It has never been implemented anywhere|It is unconstitutional|The passage says critics contend the process can become a bureaucratic formality, especially under time constraints.
In the passage, "lighter-touch alternatives" most nearly means:|Less intrusive policy instruments|Instruments that are physically lighter|Options that require less legislation but more enforcement|Alternatives that apply only to small businesses|Context indicates less intrusive instruments such as voluntary codes or public education.
What does the passage say may limit the effectiveness of RIA?|Insufficient institutional capacity and political will|Excessive public consultation|Too much reliable data|The absence of any legislative framework|The fourth paragraph states that effectiveness depends on institutional capacity and political will.
What do some observers advocate?|Embedding RIA in the earliest stages of policy development|Abolishing RIA altogether|Conducting RIA only after legislation is passed|Restricting RIA to the private sector|The passage says some observers advocate embedding RIA requirements in the earliest stages.
What does the passage describe as the most significant lesson?|RIA should not be treated as a mere compliance exercise|RIA should be abolished|RIA should be limited to economic regulation|RIA should be conducted only by external consultants|The final paragraph states that RIA should not be regarded as a mere compliance exercise.
The author's attitude towards RIA can best be described as:|Cautiously supportive|Entirely hostile|Uncritically enthusiastic|Completely indifferent|The author recognises value but notes limitations.
Which of the following is NOT mentioned as a component of a comprehensive RIA?|A cost-benefit analysis of judicial appointments|Identification of the problem|Comparison of alternative options|Arrangements for monitoring and evaluation|The passage lists problem identification, objectives, options comparison, cost-benefit and monitoring; judicial appointments are not mentioned.
Neither the minister nor the permanent secretary ____ willing to comment on the assessment.|was|were|have|being|With neither...nor, the verb agrees with the nearer subject, permanent secretary, which is singular.
The committee recommended that the assessment ____ before any legislative amendment.|be completed|is completed|completes|completing|The mandative subjunctive uses the base form.
Had the assessment been conducted earlier, the unintended consequences ____ avoided.|could have been|will be|can be|are|Third conditional referring to a hypothetical past.
Only after the consultation period ____ the full impact of the proposal.|did the department appreciate|the department appreciated|the department appreciating|has appreciate the department|Fronted restrictive expression requires inversion.
The report was criticised ____ its failure to consider regional disparities.|for|of|with|at|Criticised for is the correct collocation.
"Not only ____ the cost, but the scheme also improved service quality."|did the proposal reduce|the proposal reduced|the proposal reducing|has the proposal reduce|"Not only" at the beginning requires inversion.
The report ____ by the committee last week.|was reviewed|were reviewed|has reviewed|reviewing|Singular subject "report" requires singular passive "was reviewed".
If the department ____ the data earlier, it would have avoided the error.|had analysed|analysed|has analysed|would analyse|Third conditional uses past perfect in the if-clause.
Which sentence contains an error?|Each of the departments have submitted a response.|Each of the departments has submitted a response.|The department has submitted a response.|Every department has submitted a response.|"Each" requires a singular verb.
Choose the correct sentence.|The information provided by the agency is consistent with earlier findings.|The information provided by the agency are consistent with earlier findings.|The informations provided by the agency is consistent with earlier findings.|The information provided by the agency have been consistent with earlier findings.|"Information" is uncountable singular.
Identify the incorrect word: "The proposal will positively effect the operation of the scheme."|effect|positively|proposal|operation|"Affect" is the verb meaning influence; "effect" as a verb means bring about.
Which sentence contains an error?|The list of recommendations have been published.|The list of recommendations has been published.|The recommendations have been published.|The list was published.|"List" is singular and requires "has".
Identify the incorrect word: "The new policy will have a significant affect on staff morale."|affect|significant|policy|morale|"Effect" is the noun; "affect" is the verb.
Which sentence contains an error?|The number of applications have increased.|The number of applications has increased.|A number of applications have increased.|The applications have increased.|"The number" is singular and requires "has".
Identify the incorrect word: "The manager was complemented for her excellent report."|complemented|excellent|manager|report|"Complimented" means praised; "complemented" means completed or matched.
Which sentence contains an error?|Between you and I, the report is late.|Between you and me, the report is late.|You and I should review the report.|The report is late.|After a preposition, the object pronoun "me" is required.
Which of the following is the most concise?|The department will review the policy.|The department will undertake a review of the policy in question.|The department will engage in an activity of policy review.|The department will proceed to carry out the reviewing of the policy.|The direct verb "review" is more concise.
The assessment revealed shortcomings. ____, the department decided to revise the proposal.|Accordingly|Similarly|For instance|In contrast|"Accordingly" introduces a consequence.
Which sentence best introduces a paragraph on stakeholder consultation?|Effective policy development requires genuine consultation with affected parties.|The building was repainted last year.|The meeting concluded at noon.|Several staff members attended.|The first sentence introduces the topic of consultation.
Which of the following is most appropriate for a formal report?|The findings suggest that further evaluation is warranted.|The whole thing was pretty messy.|Everybody knew it was a mess.|It was super complicated.|Formal reports require measured, evidence-based language.
Which sentence avoids ambiguity?|The officer explained the procedure to the applicant when the latter arrived.|He explained it to him when he arrived.|The officer explained to him when he arrived.|It was explained to him when he arrived.|Naming the parties removes ambiguity.
Which sentence is most appropriate for a formal policy document?|The department will implement the revised procedure from 1 April.|The department will get the new procedure going from April.|The department is gonna start the new procedure in April.|The department will kick off the new procedure in April.|Formal register requires precise, neutral wording.
The trial produced mixed results; ____, the department decided to extend it.|nevertheless|therefore|for example|in addition|"Nevertheless" signals contrast.
Which sentence best introduces a paragraph on monitoring and evaluation?|Regular monitoring is essential to determine whether the policy is achieving its objectives.|The office moved to a new building last month.|The consultation ended at five o'clock.|Several officials attended the meeting.|The first sentence states the paragraph topic clearly.
""")



# ============================================================
# A2 — 中文運用
# ============================================================

A_ZH_PASSAGE = """
近年，特區政府積極推動公共服務數碼化，並以「智慧城市」作為長遠發展方向。
支持者認為，電子政務可縮短行政程序、降低運作成本，並讓市民突破時間及地域
限制，隨時辦理各類申請。然而，隨着服務全面電子化，部分未能掌握數碼技術的
市民，包括長者、低收入家庭及殘疾人士，卻可能因缺乏設備、網絡資源或操作
知識而逐漸被邊緣化。

有論者指出，數碼化本身並非目的，而是改善公共服務的手段。若政策設計只着重
處理效率及成本，忽略不同群體的實際處境，則所謂「便利」可能只惠及部分市民，
甚至擴大社會數碼鴻溝。因此，政府在推動電子服務的同時，應保留適量的實體櫃位，
並透過社區中心、圖書館及非政府機構提供技術支援及培訓。

另一方面，數碼政務亦涉及個人資料保障、系統安全及問責等問題。若系統設計欠妥
或監管不足，市民的個人資料可能被濫用，甚至影響公眾對政府的信任。因此，政府
應訂立清晰的資料保護指引，加強系統審計，並就重大數碼項目進行公開諮詢及風險
評估。

總括而言，數碼化改革若要真正惠及全體市民，必須兼顧效率、可及性與問責。政府
應以人為本，建立多元服務渠道，並定期檢視政策的實際成效，確保科技發展不會犧牲
社會公平。

第1至8題根據以上文章作答。
"""


A_ZH = questions("""
本文的中心思想是甚麼？|公共服務數碼化應兼顧效率、可及性與問責|政府應全面取消實體櫃位|所有長者均反對電子服務|數碼化必然擴大社會鴻溝|文章末段明確指出三者須兼顧。
根據文章，電子政務的主要好處不包括：|完全消除社會數碼鴻溝|縮短行政程序|降低運作成本|讓市民突破時間及地域限制|文章指部分市民可能被邊緣化，並非消除鴻溝。
哪些市民可能因數碼化而被邊緣化？|長者、低收入家庭及殘疾人士|高收入專業人士|年輕學生|政府官員|文章第一段明確列出。
文中「數碼鴻溝」的意思最接近：|不同群體在資訊科技使用上的差距|網絡連線速度|電腦屏幕的尺寸|電子錢包的金額|指使用資訊科技能力的差距。
作者對「全面電子化」持甚麼態度？|有所保留，主張保留適量實體櫃位|完全支持，主張立即推行|毫不關心|反對任何科技應用|作者主張保留實體櫃位並提供支援。
文中「以人為本」的意思是甚麼？|以市民的實際需要為政策出發點|以科技發展為唯一目標|以成本效益為最高原則|以行政效率為優先考慮|指以人的需要為核心。
哪項並非文章建議的措施？|強制所有市民使用電子服務|提供技術支援及培訓|保留適量實體櫃位|就重大數碼項目公開諮詢|文章沒有建議強制使用。
下列哪一標題最適合本文？|數碼政務的效率與公平之辨|如何全面取消公共服務|香港資訊科技產業發展史|電子錢包的應用|標題應概括全文主旨。
文章指出數碼政務還涉及哪些問題？|個人資料保障、系統安全及問責|只涉及成本問題|只涉及網絡速度|只涉及宣傳推廣|第三段明確指出。
政府應就重大數碼項目進行甚麼？|公開諮詢及風險評估|秘密審批|全面禁止|只作內部通知|第三段末句指出。
在一間燈光明亮的會議室裡，十幾位穿著正裝的與會者正認真地討論公司的發展方向，每個人都專注地聆聽發言者的________，偶爾在筆記本上記錄重點，整個會議氛圍既專業又有序。|講話|意見|見解|報告|「聆聽發言者的講話」符合會議發言語境。
「按部就班」的正確寫法是：|按部就班|按步就班|按部就斑|按步就斑|成語「按部就班」指依照一定次序、步驟。
「因地制宜」的意思是甚麼？|按不同地區的實際情況制定合適措施|所有地區劃一處理|忽略地區差異|只考慮經濟因素|強調按實際環境制定措施。
「審慎」的反義詞是甚麼？|魯莽|謹慎|慎重|小心|「魯莽」行事粗疏欠考慮，與「審慎」相反。
「匱乏」的意思是甚麼？|缺少|充足|平均|改善|「匱乏」指資源不足、缺少。
選擇正確的動賓配搭。|履行承諾|穿着承諾|乘搭承諾|飲用承諾|「履行承諾」是正確搭配。
哪一句關聯詞使用正確？|即使面對困難，我們也不應放棄。|即使面對困難，所以我們不放棄。|因為面對困難，但是我們不放棄。|雖然面對困難，因此我們不放棄。|「即使……也……」構成讓步關係。
下列哪一句最適合正式公函？|請於指定日期前提交所需文件。|你快啲交齊啲文件。|記住唔好咁遲交嘢。|麻煩你搞掂晒啲嘢啦。|公函應使用正式書面語。
請選出有錯別字的句子：|選舉造勢晚會上，支持者萬頭鑽動，大家高喊口號，展現出對候選人的熱烈支持。|這場藝術展覽精彩紛呈，匯集了來自世界各地的傑出作品，令人目不暇給。|這次國外旅行讓我大開眼界，體驗了不同國家的文化與風俗，收穫滿滿。|面對複雜的談判局勢，他步步為營，確保每一項決定都經過深思熟慮，以免造成損失。|「萬頭鑽動」應作「萬頭攢動」。
請選出沒有語病的句子：|這位演講者的發言不僅內容豐富，而且生動活潑，深受大家的歡迎。|這次旅行計劃得非常周密，行程安排也很緊湊，可惜天氣突然下雨了。|他昨天去公園散步時，預料到可能會下雨，因此帶了雨傘，結果果然突然下起了大雨。|通過這次比賽，不僅鍛煉了我的能力，而且使我認識到了自己的不足與缺點。|A句主謂賓搭配恰當；B「天氣突然下雨」主謂搭配不當；C「果然」與「突然」矛盾；D「通過……，不僅……」缺主語。
請選出有語病的句子：|通過今次檢討，使我們更清楚服務的不足。|今次檢討讓我們更清楚服務的不足。|我們在檢討中發現了服務的不足。|檢討結果顯示服務仍有改善空間。|「通過……，使……」令句子缺少主語。
下列句子中，哪一句的動賓搭配不正確？|我們應該履行諾言，並穿着承諾。|政府應積極回應市民訴求。|部門須嚴格遵守相關規定。|團隊應充分發揮協作精神。|「穿着承諾」動賓搭配不當，應為「實踐承諾」或「履行承諾」。
請選出有錯別字的句子：|這項政策推行後，社會各界反應熱列，紛紛提出寶貴意見。|這項政策推行後，社會各界反應熱烈，紛紛提出寶貴意見。|這項措施推行後，社會各界反應熱烈，紛紛提出寶貴意見。|這項安排推行後，社會各界反應熱烈，紛紛提出寶貴意見。|「熱列」應作「熱烈」；其餘三句沒有錯別字。
請選出詞語運用恰當的句子：|他在會議上提出的方案具體可行，獲得多數與會者支持。|他處事魯莽，凡事三思而後行，深受同事敬重。|這份報告內容空洞，論據十分充分，令人信服。|面對突發事故，他手足無措，沉着應變，成功化解危機。|A恰當；B「魯莽」與「三思而後行」矛盾；C「空洞」與「論據充分」矛盾；D「手足無措」與「沉着應變」矛盾。
請選出沒有錯別字的句子：|政府應廣泛聽取市民意見，並審慎評估政策成效。|政府應廣範聽取市民意見，並審慎評估政策成效。|政府應廣泛聽取市民意建，並審慎評估政策成效。|政府應廣泛聽取市民意見，並審慎評古政策成效。|「廣泛」「意見」「評估」均正確；「廣範」「意建」「評古」為錯別字。
請選出沒有語病的句子：|政府應定期檢視政策的實際成效。|透過推行新措施，使服務質素有所提升。|他的意見十分重要及非常關鍵。|我們必須防止問題不再惡化。|A結構完整；B「透過……，使……」缺主語；C「十分重要」與「非常關鍵」重複累贅；D「防止……不再」否定失當。
選出下列句子的正確排列次序。1. 這種創新技術為醫療診斷帶來了突破性的進展 2. 人工智能在醫療領域的應用日益廣泛 3. 使得診斷更加精確和及時 4. 特別是在影像識別和病理分析方面 5. 從而大大提高了治療的成功率|2-4-1-3-5|1-3-5-2-4|1-3-5-4-2|2-4-5-1-3|先總述應用廣泛（2），再舉例（4），指出突破（1），說明效果（3），總結提高成功率（5）。
排列工作次序：甲評估成效；乙制訂計劃；丙落實措施；丁確立目標。|丁乙丙甲|甲乙丁丙|丙甲乙丁|乙甲丙丁|先確立目標，再制訂、執行和評估。
哪一句最適合正式報告？|調查結果顯示，部分家庭需要額外支援。|大家都話好辛苦㗎。|我覺得全部人都需要幫手。|呢件事真係不得了。|正式報告需客觀、準確的書面語。
哪一句最符合正式通知的語氣？|本中心將於星期一暫停開放，敬請留意。|星期一唔好過嚟呀。|你哋自己估星期一開唔開。|我哋可能想休息下。|通知應準確交代時間和安排，語氣莊重。
哪一句沒有重複累贅？|部門將公布調查結果。|部門將公布公布調查結果。|部門將於未來稍後以後公布結果。|部門將再次重新再公布結果。|直接說「將公布」最簡潔；其餘重複「公布」「稍後以後」「再次重新」。
哪一句最能保持語氣客觀？|部分受訪者認為服務仍有改善空間。|沒有任何人會反對這項政策。|所有批評必然毫無道理。|這項服務絕對沒有缺點。|「部分受訪者認為」限定意見來源及範圍，語氣客觀。
哪一句最能避免歧義？|局長向議員解釋政策時，後者提出多項質詢。|他向他解釋政策時，他提出多項質詢。|局長解釋政策時提出多項質詢。|政策被解釋時提出多項質詢。|明確指出「局長」與「議員（後者）」，避免代詞指代不清。
「這項措施成效顯著。____，部分地區仍面對資源不足的問題。」最適合填入哪個過渡詞？|然而|因此|例如|總之|前後句為轉折關係，用「然而」最恰當。
""")

# ============================================================
# A3 — APTITUDE TEST
# ============================================================

A_APT_PASSAGE = """
第1至6題：演繹推理
第7至12題：Verbal Reasoning
第13至20題：數字推理
第21至24題：資料充分性
第25至30題：資料分析

For questions 7–12:

All permanent staff receive annual training.
Some temporary staff also receive annual training.
Only staff who complete a safety course may work in Room X.
Clara is a permanent staff member.
David works in Room X.
No information is provided about their ages.

第25至30題參考資料（虛構數據）：

分區       一月申請       二月申請
甲區          120            150
乙區          180            210
丙區          200            240
丁區          100            120
"""


A_APT = questions("""
所有甲組成員都是職員。小明是甲組成員。可推論甚麼？|小明是職員|小明不是職員|所有職員都是甲組成員|小明是主管|甲組是職員的子集合。
所有紅色文件均須覆核。文件X是紅色。|文件X須覆核|文件X毋須覆核|所有覆核文件均為紅色|文件X已獲批准|由條件直接推論。
甲比乙早到，乙比丙早到。誰最早到？|甲|乙|丙|無法確定|甲早於乙，乙早於丙。
沒有經理是實習生。小王是經理。|小王不是實習生|小王是實習生|所有實習生都是經理|小王沒有工作|兩個集合互不重疊。
若會議舉行，秘書必定出席。秘書沒有出席。|會議沒有舉行|會議必定舉行|秘書必定生病|會議延期一天|使用逆否命題。
甲乙丙排隊，甲在乙前，丙在甲前。次序為何？|丙甲乙|甲乙丙|乙甲丙|甲丙乙|按兩個先後條件排列。
Clara receives annual training.|True|False|Cannot determine|Both true and false|All permanent staff receive annual training.
David completed a safety course.|True|False|Cannot determine|Both true and false|Completing the course is necessary for working in Room X.
No temporary staff receive annual training.|False|True|Cannot determine|Both true and false|Some temporary staff receive training.
Clara works in Room X.|Cannot determine|True|False|Both true and false|Her work location is not stated.
David is a permanent staff member.|Cannot determine|True|False|Both true and false|His employment type is not stated.
Clara is older than David.|Cannot determine|True|False|Both true and false|No age information is provided.
數列：3、7、15、31、63，按相同規律下一項是甚麼？|127|126|125|129|每項乘2再加1。
數列：2、6、12、20、30，按相同規律下一項是甚麼？|42|40|44|48|相鄰差為4、6、8、10、12。
服務費由400元增加至460元，升幅是多少？|15%|12%|20%|60%|60除以400等於15%。
五名職員平均每人每天處理24宗申請，共處理多少宗？|120|96|144|100|5乘24等於120。
甲乙人數比例為3比5，共64人，甲組有多少人？|24|40|32|16|64乘3除以8等於24。
8人用6天完成工作，效率相同下12人需多少天？|4|5|8|9|48人日除以12等於4天。
原價800元，先減價20%，再減價10%，現價多少？|576|560|600|640|800乘0.8再乘0.9等於576。
一輛車以每小時60公里行駛90分鐘，共行駛多少公里？|90|60|120|75|90分鐘等於1.5小時。
求x。資料一：x加5等於12。資料二：x為正數。|只有資料一充分|只有資料二充分|兩項合併才充分|合併仍不充分|資料一可直接求出x等於7。
求長方形面積。資料一：長為8。資料二：闊為5。|兩項合併才充分|只有資料一充分|只有資料二充分|合併仍不充分|面積需要長和闊。
求某班總人數。資料一：男生15人。資料二：女生比男生多3人。假設只有兩組。|兩項合併才充分|只有資料一充分|只有資料二充分|合併仍不充分|男15人，女18人，合共33人。
求x的確切數值。資料一：x大於5。資料二：x小於20。|合併仍不充分|只有資料一充分|只有資料二充分|兩項合併才充分|範圍不能確定唯一數值。
根據資料表，一月份申請總數是多少？|600|620|650|720|120加180加200加100等於600。
根據資料表，二月份申請總數是多少？|720|700|680|740|150加210加240加120等於720。
二月相對一月的總申請數增幅是多少？|20%|15%|25%|30%|增加120宗，除以600等於20%。
哪一區申請數的絕對增幅最大？|丙區|甲區|乙區|丁區|丙區增加40宗。
甲區的申請數增幅是多少？|25%|20%|30%|15%|增加30宗，除以120等於25%。
二月份丙區申請佔總申請約多少？|33.3%|25%|40%|50%|240除以720等於三分之一。
""")


# ============================================================
# B1 — USE OF ENGLISH
# ============================================================

B_EN_PASSAGE = """
The concept of "age-friendly cities" has gained considerable traction among
urban planners and public health specialists. An age-friendly city is one in
which policies, services and structures are designed to enable older
residents to live safely, enjoy good health and participate fully in
community life. The framework typically addresses eight domains: outdoor
spaces and buildings, transportation, housing, social participation, respect
and social inclusion, civic participation and employment, communication and
information, and community and health services.

Advocates argue that age-friendly design benefits not only older people but
society as a whole. Accessible pavements, well-lit streets and reliable
public transport, for example, improve mobility for wheelchair users, parents
with prams and people carrying heavy shopping. Similarly, opportunities for
social participation can reduce isolation and improve mental well-being
across age groups.

Sceptics, however, warn that the concept risks becoming a branding exercise.
A city may declare itself "age-friendly" after implementing a handful of
visible projects — a bench here, a handrail there — without addressing deeper
structural barriers such as inadequate public transport in peripheral
districts, unaffordable housing or limited access to primary healthcare.
Without sustained investment and meaningful involvement of older residents in
decision-making, such initiatives may produce symbolic rather than
substantive change.

A further concern relates to measurement. Because the framework encompasses
multiple domains, progress is difficult to quantify. Some cities have
developed indicators covering accessibility, service utilisation and
subjective well-being, but data are often incomplete or inconsistent across
districts. Without robust monitoring, it is difficult to determine whether
age-friendly initiatives are delivering genuine improvements or merely
generating favourable publicity.

Critics also note that the language of "age-friendliness" can obscure
inequality. Older people are not a homogeneous group; their needs vary
considerably according to income, health status, housing tenure and caring
responsibilities. Policies designed around the assumed preferences of the
middle-class retiree may fail to reach those living in poverty or in
inadequate housing. A genuinely age-friendly city must therefore be attentive
to diversity within the older population and must embed equity considerations
into its planning processes.

In short, the age-friendly cities framework offers a useful vocabulary for
thinking about urban design and social inclusion. Its value, however, depends
on whether it is translated into sustained investment, genuine participation
and rigorous evaluation — rather than being reduced to a slogan on a municipal
website.
"""


B_EN = questions("""
What is the main purpose of the passage?|To examine both the promise and limitations of the age-friendly cities framework|To argue that older people should move to rural areas|To describe the history of urban planning|To promote a particular brand of city|The passage considers the framework's strengths and weaknesses.
According to the passage, an age-friendly city is one in which:|Policies and structures enable older residents to live safely and participate fully|All residents are over 65|Cars are banned from city centres|Only young people can access services|The first paragraph defines the concept.
How many domains does the framework typically address?|Eight|Three|Twelve|Five|The passage lists eight domains.
Which of the following is NOT mentioned as a domain?|Regulation of financial markets|Transportation|Housing|Social participation|Financial market regulation is not among the eight domains.
According to advocates, who benefits from age-friendly design?|Society as a whole, not only older people|Only older people|Only property developers|Only tourists|The passage says advocates argue it benefits society as a whole.
What do sceptics warn about?|The concept risks becoming a branding exercise|The concept is too expensive to discuss|The concept has no advocates|The concept is legally prohibited|The third paragraph states this warning.
According to the passage, which of the following is a deeper structural barrier?|Inadequate public transport in peripheral districts|The colour of benches|The absence of municipal websites|The size of street signs|The passage lists inadequate transport, unaffordable housing and limited primary healthcare access.
What is needed to avoid symbolic rather than substantive change?|Sustained investment and meaningful involvement of older residents|Occasional publicity events|A single flagship project|Reliance on private developers alone|The passage says sustained investment and meaningful involvement are needed.
Why is progress difficult to quantify?|Because the framework encompasses multiple domains and data are often incomplete|Because no indicators exist anywhere|Because older people refuse to participate|Because the framework is too new|The fourth paragraph explains this.
What does the author suggest at the end of the passage?|The framework's value depends on sustained investment, participation and evaluation|The framework should be abandoned|The framework has already succeeded everywhere|The framework is only relevant to small towns|The final paragraph states this.
The number of older residents in the district ____ increased significantly.|has|have|were|are|The number of takes a singular verb.
The data ____ that further investment is required.|suggest|suggests|is suggesting|has suggested|Data treated as plural takes suggest.
One of the proposals ____ rejected by the committee.|was|were|have been|are|One is the singular subject.
The initiative is consistent ____ the framework's objectives.|with|to|for|at|Consistent with is the correct collocation.
Not only ____ the scheme improve accessibility, but it also enhanced social participation.|did|does|has|was|Not only at the beginning requires inversion.
The team reviewed the evidence, consulted residents and ____ a report.|prepared|preparing|prepares|to prepare|Parallel past-tense verbs are required.
The scheme improved accessibility. ____, it did little to address housing affordability.|However|Similarly|For example|In other words|However introduces a contrasting point.
The findings ____ that further evaluation is warranted.|indicate|indicates|indicating|indication|Plural findings require indicate.
Which sentence contains an error?|Each of the proposals have been reviewed.|Each of the proposals has been reviewed.|Each proposal has been reviewed.|Every proposal has been reviewed.|Each requires a singular verb.
Choose the correct sentence.|The information provided by the agency is consistent with earlier findings.|The information provided by the agency are consistent with earlier findings.|The informations provided by the agency is consistent with earlier findings.|The information provided by the agency have been consistent with earlier findings.|Information is uncountable singular.
Identify the incorrect word: The new policy will have a significant affect on staff morale.|affect|significant|policy|morale|Effect is the noun; affect is the verb.
Identify the incorrect word: The manager was complemented for her excellent report.|complemented|excellent|manager|report|Complimented means praised; complemented means completed or matched.
Which sentence contains an error?|Between you and I, the report is late.|Between you and me, the report is late.|You and I should review the report.|The report is late.|After a preposition, the object pronoun me is required.
Which sentence contains an error?|The list of recommendations have been published.|The list of recommendations has been published.|The recommendations have been published.|The list was published.|List is singular and requires has.
Which sentence contains an error?|Neither the minister nor the permanent secretary were willing to comment.|Neither the minister nor the permanent secretary was willing to comment.|The minister and the permanent secretary were willing to comment.|The minister was willing to comment.|With neither...nor, the verb agrees with the nearer subject.
Which sentence contains an error?|The report was criticised of its failure to consider regional disparities.|The report was criticised for its failure to consider regional disparities.|The report was criticised for failing to consider regional disparities.|The report was criticised because it failed to consider regional disparities.|Criticised for is the correct collocation.
Which of the following is the most concise?|The council will evaluate the scheme.|The council will undertake an evaluation of the scheme in question.|The council will engage in an activity of scheme evaluation.|The council will proceed to carry out the evaluating of the scheme.|The direct verb evaluate is more concise.
The assessment revealed shortcomings. ____, the department decided to revise the proposal.|Accordingly|Similarly|For instance|In contrast|Accordingly introduces a consequence.
Which sentence best introduces a paragraph on stakeholder consultation?|Effective policy development requires genuine consultation with affected parties.|The building was repainted last year.|The meeting concluded at noon.|Several staff members attended.|The first sentence introduces the topic of consultation.
Which of the following is most appropriate for a formal report?|The findings suggest that further evaluation is warranted.|The whole thing was pretty messy.|Everybody knew it was a mess.|It was super complicated.|Formal reports require measured, evidence-based language.
Which sentence avoids ambiguity?|The officer explained the procedure to the applicant when the latter arrived.|He explained it to him when he arrived.|The officer explained to him when he arrived.|It was explained to him when he arrived.|Naming the parties removes ambiguity.
Which sentence is most appropriate for a formal policy document?|The department will implement the revised procedure from 1 April.|The department will get the new procedure going from April.|The department is gonna start the new procedure in April.|The department will kick off the new procedure in April.|Formal register requires precise, neutral wording.
The trial produced mixed results; ____, the department decided to extend it.|nevertheless|therefore|for example|in addition|Nevertheless signals contrast.
Which sentence best introduces a paragraph on monitoring and evaluation?|Regular monitoring is essential to determine whether the policy is achieving its objectives.|The office moved to a new building last month.|The consultation ended at five o'clock.|Several officials attended the meeting.|The first sentence states the paragraph topic clearly.
""")

# ============================================================
# B2 — 中文運用
# ============================================================

B_ZH_PASSAGE = """
隨着香港人口持續高齡化，社會對安老服務的需求不斷上升。現時，大部分長者
仍居於社區，只有部分因健康或家庭因素而入住安老院舍。然而，社區照顧服務
的供應、人手及質素，長期未能完全配合實際需要。不少家庭照顧者須同時兼顧
工作、照顧長者及照顧子女，承受沉重的時間及精神壓力。

有觀點認為，政府應大幅增加安老院舍宿位，以紓緩家庭照顧者的負擔。支持者
指出，院舍能提供二十四小時專業照顧，對體弱長者較為合適。然而，反對者則
認為，院舍服務涉及土地、人手及經常性開支，供應難以在短期內大幅增加；而且
部分長者希望在熟悉的社區安老，院舍未必符合其意願。

另一種意見主張大力發展社區照顧，包括日間護理中心、長者鄰舍中心、家居照顧
服務及暫託服務。這類服務可讓長者在社區內獲得支援，同時減輕家庭照顧者的
壓力。不過，社區照顧服務同樣面對人手不足、服務地區差異及輪候時間過長等
問題，若缺乏規劃及資源配合，成效亦會受到限制。

事實上，院舍照顧與社區照顧並非互相排斥。政府應按長者的健康狀況、家庭支援
及個人意願，提供分層的照顧安排，並加強照顧者支援，包括培訓、心理輔導、
經濟援助及緊急支援服務。此外，政府亦應定期檢視服務需求、人手供應及資源
分配，確保政策能回應社會變遷。

安老政策的最終目標，不應只是增加服務數量，而是提升長者的生活質素，並維護
其尊嚴及自主。政府、家庭、社區及私營機構應共同承擔責任，建立可持續的安老
服務體系。

第1至8題根據以上文章作答。
"""


B_ZH = questions("""
本文主要討論甚麼？|安老服務應採取院舍與社區照顧並行的分層策略|所有長者必須入住院舍|取消家庭照顧安排|長者不應使用社區服務|文章主張多元服務配合不同需要。
根據文章，大部分長者現時居於何處？|社區|安老院舍|醫院|海外|文章指出大部分長者仍居於社區。
家庭照顧者面對甚麼困難？|須同時兼顧工作、照顧長者及子女|完全沒有家庭責任|所有服務均免費|工作時間必定縮短|多重責任造成沉重時間及精神壓力。
支持增加院舍宿位的理由不包括：|院舍服務可即時大量增加供應|院舍提供二十四小時專業照顧|院舍對體弱長者較為合適|院舍可紓緩家庭照顧者負擔|文章指出院舍供應難以在短期內大幅增加。
反對大幅增加院舍宿位的原因包括：|涉及土地、人手及經常性開支|長者人數太少|院舍完全沒有需求|政府不能提供任何服務|文章列出土地、人手及開支等限制。
哪項是文章建議的社區照顧服務？|暫託服務|取消日間護理中心|減少所有培訓|禁止家庭照顧|文章明確提出暫託服務。
社區照顧服務面對甚麼問題？|人手不足、地區差異及輪候時間過長|完全沒有需求|所有服務均免費|政府不再資助|文章指出社區照顧同樣面對人手等問題。
作者認為安老政策的最終目標是甚麼？|提升長者生活質素並維護其尊嚴及自主|只增加服務數量|只減少政府開支|只增加院舍宿位|文章末段指出最終目標。
「分層的照顧安排」在文中的意思是甚麼？|按長者的健康狀況、家庭支援及個人意願提供不同層次服務|把所有長者安排在同一層|只提供單一服務|只照顧院舍長者|分層指按需要區分層次。
作者對安老服務發展的態度可概括為：|主張院舍與社區照顧互相配合並加強照顧者支援|完全否定院舍服務|只支持私營機構承擔責任|認為政府不應介入|文章強調兩者並非互相排斥，應共同承擔責任。
在一間燈光明亮的會議室裡，十幾位穿著正裝的與會者正認真地討論公司的發展方向，每個人都專注地聆聽發言者的________，偶爾在筆記本上記錄重點，整個會議氛圍既專業又有序。|講話|意見|見解|報告|「聆聽發言者的講話」符合會議發言語境；「講話」指發言內容。
「按部就班」的正確寫法是：|按部就班|按步就班|按部就斑|按步就斑|成語「按部就班」指依照一定的次序、步驟。
「義不容辭」的意思是甚麼？|道義上不能推辭|故意推辭|按條件接受|完全拒絕|「義不容辭」表示道義上不能推辭。
「審慎」的反義詞是甚麼？|魯莽|謹慎|慎重|小心|「魯莽」行事粗疏欠考慮，與「審慎」相反。
「匱乏」的意思是甚麼？|缺少|充足|平均|改善|「匱乏」指物資或資源不足、缺少。
「有關部門正____問題的成因。」|研究|乘搭|佩戴|刊印|「研究成因」是正確動賓搭配。
「為確保計劃順利推行，各方應加強____。」|協調|阻礙|分裂|拖延|「加強協調」有助不同持份者合作。
「縱使資源有限，政府____應照顧弱勢社群。」|仍然|所以|否則|因為|「縱使……仍然……」構成讓步關係。
請選出有錯別字的句子：|選舉造勢晚會上，支持者萬頭鑽動，大家高喊口號，展現出對候選人的熱烈支持。|這場藝術展覽精彩紛呈，匯集了來自世界各地的傑出作品，令人目不暇給。|這次國外旅行讓我大開眼界，體驗了不同國家的文化與風俗，收穫滿滿。|面對複雜的談判局勢，他步步為營，確保每一項決定都經過深思熟慮，以免造成損失。|「萬頭鑽動」應作「萬頭攢動」；「攢動」指聚集、湧動。
請選出沒有語病的句子：|這位演講者的發言不僅內容豐富，而且生動活潑，深受大家的歡迎。|這次旅行計劃得非常周密，行程安排也很緊湊，可惜天氣突然下雨了。|他昨天去公園散步時，預料到可能會下雨，因此帶了雨傘，結果果然突然下起了大雨。|通過這次比賽，不僅鍛煉了我的能力，而且使我認識到了自己的不足與缺點。|A句主謂賓搭配恰當；B「天氣突然下雨」主謂搭配不當；C「果然」與「突然」矛盾；D「通過……，不僅……」缺主語。
請選出沒有語病的句子：|我們必須提高服務質素。|我們必須增加服務質素的提高。|我們對服務質素進行提高的增加。|透過改革，使服務質素有所提高。|A句結構完整；B、C句式雜糅及重複；D「透過……，使……」導致缺主語。
請選出有錯別字的句子：|他做事一向按步就班，從不急于求成。|這項措施旨在防患於未然，減少意外發生。|面對困局，他仍能明辨是非，堅守原則。|這次合作進展順利，雙方都感到十分滿意。|「按步就班」應作「按部就班」。
請選出詞語運用恰當的句子：|他在會議上提出的方案具體可行，獲得多數與會者支持。|他處事魯莽，凡事三思而後行，深受同事敬重。|這份報告內容空洞，論據十分充分，令人信服。|面對突發事故，他手足無措，沉着應變，成功化解危機。|A恰當；B「魯莽」與「三思而後行」矛盾；C「空洞」與「論據充分」矛盾；D「手足無措」與「沉着應變」矛盾。
下列句子中，哪一句的動賓搭配不正確？|我們應該履行諾言，並穿着承諾。|政府應積極回應市民訴求。|部門須嚴格遵守相關規定。|團隊應充分發揮協作精神。|「穿着承諾」動賓搭配不當，應為「實踐承諾」或「履行承諾」。
請選出有語病的句子：|通過今次檢討，使我們更清楚服務的不足。|今次檢討讓我們更清楚服務的不足。|我們在檢討中發現了服務的不足。|檢討結果顯示服務仍有改善空間。|「通過……，使……」令句子缺少主語。
請選出沒有錯別字的句子：|這項政策推行後，社會各界反應熱烈，紛紛提出寶貴意見。|這項政策推行後，社會各界反應熱烈，紛紛提出保貴意見。|這項政策推行後，社會各界反應熱列，紛紛提出寶貴意見。|這項政策推行後，社會各界反應熱烈，紛紛提出寶貴意建。|「寶貴意見」正確；「保貴」「熱列」「意建」均為錯別字。
選出下列句子的正確排列次序。1. 這種創新技術為醫療診斷帶來了突破性的進展 2. 人工智能在醫療領域的應用日益廣泛 3. 使得診斷更加精確和及時 4. 特別是在影像識別和病理分析方面 5. 從而大大提高了治療的成功率|2-4-1-3-5|1-3-5-2-4|1-3-5-4-2|2-4-5-1-3|先總述人工智能應用廣泛（2），再舉影像及病理為例（4），接着指出突破性進展（1），說明效果（3），最後總結提高成功率（5）。
排列工作次序：甲評估成效；乙制訂計劃；丙落實措施；丁確立目標。|丁乙丙甲|甲乙丁丙|丙甲乙丁|乙甲丙丁|先確立目標（丁），再制訂計劃（乙）、落實措施（丙），最後評估成效（甲）。
哪一句最適合正式報告？|調查結果顯示，部分家庭需要額外支援。|大家都話好辛苦㗎。|我覺得全部人都需要幫手。|呢件事真係不得了。|正式報告需客觀、準確的書面語。
哪一句最符合正式通知的語氣？|本中心將於星期一暫停開放，敬請留意。|星期一唔好過嚟呀。|你哋自己估星期一開唔開。|我哋可能想休息下。|通知應準確交代時間和安排，語氣莊重。
哪一句沒有重複累贅？|部門將公布調查結果。|部門將公布公布調查結果。|部門將於未來稍後以後公布結果。|部門將再次重新再公布結果。|直接說「將公布」最簡潔；其餘重複「公布」「稍後以後」「再次重新」。
哪一句最能保持語氣客觀？|部分受訪者認為服務仍有改善空間。|沒有任何人會反對這項政策。|所有批評必然毫無道理。|這項服務絕對沒有缺點。|「部分受訪者認為」限定意見來源及範圍，語氣客觀。
哪一句最能避免歧義？|局長向議員解釋政策時，後者提出多項質詢。|他向他解釋政策時，他提出多項質詢。|局長解釋政策時提出多項質詢。|政策被解釋時提出多項質詢。|明確指出「局長」與「議員（後者）」，避免代詞指代不清。
「這項措施成效顯著。____，部分地區仍面對資源不足的問題。」最適合填入哪個過渡詞？|然而|因此|例如|總之|前後句為轉折關係，用「然而」最恰當。
""")


# ============================================================
# B3 — APTITUDE TEST
# ============================================================

B_APT_PASSAGE = """
第1至6題：演繹推理
第7至12題：Verbal Reasoning
第13至20題：數字推理
第21至24題：資料充分性
第25至30題：資料分析

For questions 7–12:

All regional managers attend a monthly meeting.
No trainee is a regional manager.
Some trainees work in the finance division.
Helen is a trainee.
Peter is a regional manager.
Only employees who have submitted a report may attend
the monthly meeting.

第25至30題參考資料（虛構數據）：

中心       第一季服務人次       第二季服務人次
A中心            240                  300
B中心            320                  400
C中心            160                  200
D中心             80                  140
"""


B_APT = questions("""
所有獲批申請均已完成審核。申請Y獲批。|申請Y已完成審核|申請Y未完成審核|所有審核申請均獲批|申請Y一定今天提交|獲批表示已完成審核。
所有主管均已接受培訓。小李未接受培訓。|小李不是主管|小李是主管|小李必定是實習生|小李是培訓導師|根據逆否命題。
甲高於乙，丙高於甲，丁低於乙。誰最高？|丙|甲|乙|丁|完整次序為丙甲乙丁。
所有A都是B，沒有B是C。可推出甚麼？|沒有A是C|所有C都是A|部分A是C|所有B都是A|A位於B集合內，B與C互斥。
若下雨，活動便延期。活動沒有延期。|沒有下雨|一定下雨|活動一定取消|活動一定在室內舉行|根據逆否命題。
四人排隊。甲在乙前，乙在丙前，丁在丙後。誰排第三？|丙|甲|乙|丁|排列為甲乙丙丁。
Peter attends a monthly meeting.|True|False|Cannot determine|Both true and false|All regional managers attend the meeting.
Helen is a regional manager.|False|True|Cannot determine|Both true and false|No trainee is a regional manager.
Peter has submitted a report.|True|False|Cannot determine|Both true and false|Meeting attendees must have submitted a report.
Helen works in finance.|Cannot determine|True|False|Both true and false|Some trainees work there but Helen is not identified.
All trainees work in finance.|Cannot determine|True|False|Both true and false|Some does not establish whether all do.
No trainee works in finance.|False|True|Cannot determine|Both true and false|The passage explicitly says some do.
數列：5、10、20、40、80，按相同規律下一項是甚麼？|160|120|140|180|每項乘2。
數列：1、4、9、16、25，按相同規律下一項是甚麼？|36|30|32|49|下一項是6的平方。
某中心每小時處理75宗申請，8小時處理多少宗？|600|525|675|750|75乘8等於600。
使用人數由250增至300，升幅是多少？|20%|25%|15%|50%|50除以250等於20%。
甲乙丙人數比例為2比3比5，共120人，乙組有多少人？|36|24|60|48|120乘3除以10等於36。
工程由15人用12天完成，20人在相同效率下需多少天？|9|8|10|16|180人日除以20等於9天。
貨品減價25%後售價450元，原價是多少？|600|562.5|625|575|450除以0.75等於600。
四個數字平均數為32，其中三個是20、34、40。第四個是多少？|34|32|36|38|總和128減去94等於34。
求x。資料一：2x等於18。資料二：x小於20。|只有資料一充分|只有資料二充分|兩項合併才充分|合併仍不充分|資料一可求得x等於9。
求三角形面積。資料一：底為10。資料二：相應高度為6。|兩項合併才充分|只有資料一充分|只有資料二充分|合併仍不充分|底乘高除以2等於30。
求會議確切出席人數。資料一：超過20人。資料二：少於30人。|合併仍不充分|只有資料一充分|只有資料二充分|兩項合併才充分|可能有21至29人。
求x。資料一：x是一個整數。資料二：x減4等於8。|只有資料二充分|只有資料一充分|兩項合併才充分|合併仍不充分|資料二直接得出x等於12。
根據資料表，第一季服務總人次是多少？|800|780|820|840|240加320加160加80等於800。
第二季服務總人次是多少？|1040|1000|1020|1080|300加400加200加140等於1040。
第二季較第一季整體增幅是多少？|30%|20%|25%|35%|240除以800等於30%。
哪一中心的百分比增幅最高？|D中心|A中心|B中心|C中心|D中心由80增至140，升幅75%。
B中心兩季合共多少服務人次？|720|700|680|740|320加400等於720。
第一季C中心佔總人次多少？|20%|25%|15%|30%|160除以800等於20%。
""")


# ============================================================
# A4 — CHINESE ESSAY
# ============================================================

A_CHINESE_ESSAY = {

    "title": "人口高齡化與照顧者支援：院舍與社區照顧的取捨",

    "minutes": 75,

    "prompt": """
香港人口高齡化趨勢持續。根據政府統計處的推算，65歲及以上人口的比例將在
未來二十年顯著上升，而工作年齡人口的比例則相應下降。人口結構的轉變，
不僅影響勞動力供應、醫療開支及公共財政的可持續性，亦對家庭照顧安排帶來
深遠影響。

現時，大部分長者居於社區，由家庭成員提供不同程度的照顧。不少家庭照顧者
須同時兼顧全職工作、照顧長者及照顧子女，承受沉重的時間、精神及經濟壓力。
部分照顧者更因照顧責任而被迫減少工作時數、轉任兼職，甚至退出勞動市場，
進一步加劇人力資源的緊張。

在政策層面，社會對安老服務的發展方向存在不同觀點。有意見認為，政府應
集中資源大幅增加安老院舍宿位，以提供二十四小時專業照顧，並紓緩家庭照顧者
的負擔。支持者指出，院舍服務對體弱、認知障礙或缺乏家庭支援的長者較為
合適。然而，反對者則指出，院舍服務涉及土地、人手及經常性開支，供應難以
在短期內大幅增加；而且部分長者希望在熟悉的社區安老，院舍未必符合其意願。

另一種意見主張大力發展社區照顧服務，包括日間護理中心、長者鄰舍中心、
家居照顧服務、暫託服務及照顧者支援。支持者認為，社區照顧可讓長者在熟悉
的環境中獲得支援，同時減輕家庭照顧者的壓力，並有助維持長者的社交網絡
及自主能力。不過，社區照顧服務同樣面對人手不足、服務地區差異、輪候時間
過長及質素參差等問題，若缺乏規劃及資源配合，成效亦會受到限制。

此外，照顧者支援政策亦備受關注。現時，照顧者面對的困難包括缺乏專業指導、
缺乏喘息空間、經濟負擔沉重及缺乏緊急支援。部分照顧者因長期壓力而出現
情緒問題，甚至影響健康。社會上有意見認為，政府應設立照顧者津貼、提供
培訓及心理輔導、發展暫託服務，並推動家庭友善的僱傭政策。

請分析人口高齡化對香港家庭及公共服務造成的挑戰，比較「增加院舍宿位」與
「發展社區照顧」兩種政策方向的優點和限制，並就照顧者支援提出具體、可行
及具成本效益的改善建議。請以香港的實際情況作答。

建議字數：1,000至1,200字。
考試時間：75分鐘。
""",

    "guide": """
【建議中心論點】

人口高齡化並非單純的福利問題，而是涉及醫療、勞動力、家庭結構及公共財政
的長遠挑戰。政府應建立以社區照顧為基礎、院舍服務為支援、照顧者支援為
核心的多元制度，並以實證為本定期檢討成效。

【第一部分：問題背景】

一、人口結構轉變：65歲及以上人口比例上升，工作年齡人口比例下降。
二、醫療及長期護理需求增加，公共財政壓力上升。
三、家庭結構轉變：家庭規模縮小，照顧者人數減少。
四、照顧者承受時間、精神及經濟壓力，部分人被迫退出勞動市場。

【第二部分：政策比較】

增加院舍宿位：
優點：提供二十四小時專業照顧；對體弱、認知障礙或缺乏家庭支援的長者較
合適；可紓緩家庭照顧者壓力。
限制：涉及土地、人手及經常性開支；供應難以在短期內大幅增加；部分長者
希望在熟悉的社區安老；院舍未必符合其意願。

發展社區照顧：
優點：讓長者在熟悉的環境中獲得支援；有助維持社交網絡及自主能力；可
減輕家庭照顧者壓力；成本相對較低。
限制：同樣面對人手不足、地區差異、輪候時間過長及質素參差等問題；若
缺乏規劃及資源配合，成效受限。

【第三部分：照顧者支援】

一、照顧者津貼及經濟援助。
二、照顧者培訓及心理輔導。
三、暫託服務及緊急支援。
四、家庭友善僱傭政策。
五、社區網絡及義工支援。

【第四部分：改善建議】

1. 按長者健康狀況、家庭支援及個人意願，提供分層照顧安排。
2. 擴大日間護理中心、長者鄰舍中心、家居照顧服務及暫託服務。
3. 設立地區一站式轉介平台，協調醫療、社福及社區資源。
4. 為照顧者提供培訓、心理輔導、經濟援助及緊急支援。
5. 推動家庭友善工作安排，包括彈性上班時間及照顧者假期。
6. 加強院舍及社區照顧的人手培訓及專業發展。
7. 按實際照顧需要分配資源，並定期檢視服務需求。

【第五部分：成效評估】

比較服務輪候時間、使用率、照顧者壓力、服務滿意程度、長者生活質素及
每名受惠者的平均成本。

【結論】

政府不宜只依賴單一政策工具，而應按長者及家庭的不同需要提供分層支援，
並建立可持續的安老服務體系。
""",
}



# ============================================================
# A5 — ENGLISH ESSAY
# ============================================================

A_ENGLISH_ESSAY = {

    "title": "Artificial Intelligence in Public Services: Opportunities, Risks and Governance",

    "minutes": 75,

    "prompt": """
Governments around the world are increasingly deploying artificial intelligence
(AI) in the delivery of public services. Applications range from chatbots that
handle routine enquiries and automated systems that process applications, to
predictive tools used in resource allocation and risk assessment. In Hong Kong,
several government departments have introduced AI-enabled services, and the
Government has signalled its intention to accelerate the adoption of digital
and smart technologies across the public sector.

Proponents argue that AI can improve administrative efficiency, reduce
repetitive workload, shorten processing times and provide more convenient
services to citizens. AI-enabled systems can operate around the clock, handle
large volumes of data, and support multilingual communication. In some cases,
AI tools have been used to identify patterns that would be difficult for
human officers to detect, and to prioritise cases for human review.

However, the use of AI in public services raises significant concerns. First,
AI systems may produce inaccurate or misleading outputs, particularly when
trained on incomplete or biased data. Second, the collection and processing
of personal data raise privacy and data protection issues. Third, it may be
unclear who is accountable when an automated decision causes harm. Fourth,
citizens with limited digital skills — including some older people, low-income
households and persons with disabilities — may be unable to access or use
AI-enabled services. Fifth, excessive reliance on automated recommendations
may erode professional judgement and public trust.

These concerns have prompted calls for stronger governance. Some commentators
advocate a "human-in-the-loop" approach, in which AI supports rather than
replaces human decision-making, particularly for decisions affecting
individuals' rights or entitlements. Others call for transparency about how AI
systems work, accessible channels for correction and complaint, and
independent auditing of automated systems. There are also proposals to require
pilot programmes and impact assessments before large-scale deployment.

Write an essay analysing the opportunities and challenges associated with the
use of artificial intelligence in Hong Kong's public services. Discuss the
conditions under which AI can strengthen public administration, examine the
risks it poses to fairness, accountability and accessibility, and recommend
practical governance measures that the Government could adopt. Your
recommendations should be specific, feasible and proportionate.

Suggested length: 700–900 words.
Time allowed: 75 minutes.
""",

    "guide": """
SUGGESTED CENTRAL ARGUMENT

The Government should adopt artificial intelligence selectively, under clear
governance arrangements, while preserving human accountability and equal
access to public services.

1. INTRODUCTION

Explain the growing role of AI in public administration. Establish that
administrative efficiency must be balanced against transparency, fairness and
accessibility.

2. POTENTIAL BENEFITS

- Faster responses to routine enquiries.
- Reduced repetitive administrative work.
- Improved processing times for applications.
- Better allocation of human resources.
- Multilingual assistance.
- Greater convenience for service users.

3. POTENTIAL CHALLENGES

- Incorrect or misleading outputs.
- Bias in training data.
- Personal data protection concerns.
- Unequal access to digital technology.
- Excessive dependence on automated recommendations.
- Unclear accountability for automated decisions.
- Erosion of professional judgement and public trust.

4. PRACTICAL RECOMMENDATIONS

- Introduce limited pilot programmes before wider expansion.
- Retain human review for decisions affecting individuals' rights or entitlements.
- Publish clear information about how AI systems work.
- Provide accessible channels for correction and complaint.
- Maintain telephone and counter services.
- Provide training for public officers.
- Conduct independent audits of automated systems.
- Require impact assessments before large-scale deployment.

5. EVALUATION

Compare processing times, error rates, complaint rates, user satisfaction,
accessibility and data protection compliance before expanding the programme.

6. CONCLUSION

Artificial intelligence should support professional judgement rather than
replace public accountability. Governance arrangements should be proportionate
to the risks involved.

USEFUL EXPRESSIONS

- evidence-based decision-making
- equitable access to public services
- administrative efficiency
- public accountability
- proportionate safeguards
- measurable performance indicators
- human-in-the-loop
- algorithmic transparency
- data protection impact assessment
""",
}



# ============================================================
# B4 — CHINESE ESSAY
# ============================================================

B_CHINESE_ESSAY = {

    "title": "極端天氣與城市應變：基建、社區與弱勢群體",

    "minutes": 75,

    "prompt": """
近年，極端天氣事件在全球範圍內日益頻繁。香港亦多次經歷破紀錄的高溫、
暴雨及熱帶氣旋，對城市運作、公共交通、戶外工作、樓宇安全及社區支援
構成重大挑戰。天文台多次發出酷熱天氣警告及暴雨警告，部分地區出現水浸、
山泥傾瀉及停電等情況，影響市民的日常生活。

極端天氣對不同群體的影響並不均等。戶外工作者（包括建築工人、清潔工人、
外賣員及保安員）在酷熱天氣下工作，面對中暑及其他健康風險，部分人因工作
安排而難以避免在高溫時段戶外工作。長者、獨居人士、低收入家庭及居住在
劏房或不適切居所的人士，可能缺乏足夠的冷氣、通風或社區支援，在極端天氣
下更為脆弱。此外，交通中斷亦可能影響上班、上學及緊急服務。

在政策層面，社會對應對極端天氣的方向存在不同觀點。有意見認為，政府應
優先投資大型基建及工程，包括改善排水系統、加固斜坡、提升樓宇抗風能力
及增加城市綠化，以從根本上提升城市抵禦極端天氣的能力。支持者指出，大型
基建的效益較為長遠，能減少重複發生的經濟損失及人命傷亡。然而，反對者則
指出，大型工程成本高昂、施工時間長，而且未必能即時回應社區的實際需要。

另一種意見主張把更多資源投放於社區支援、公眾教育及保障弱勢群體的措施，
包括設立臨時避暑中心、加強社區網絡、改善資訊發布、制訂清晰的工作及公共
服務應變安排，並主動關顧有特殊需要的居民。支持者認為，這類措施能較快回應
市民需要，並有助提升社區的應變能力。不過，反對者則指出，若缺乏基建的長期
配合，單靠社區措施難以從根本上減低極端天氣帶來的風險。

此外，極端天氣的應變亦涉及跨部門協調、資訊發布、應急物資供應及復原工作。
若各部門之間的協調不足，或資訊發布不及時，市民可能難以及時採取適當的防護
措施。因此，有觀點認為政府應檢討現行的應變機制，加強跨部門演練，並定期
向公眾發布風險資訊。

請分析極端天氣對香港社會的影響，比較「優先投資大型基建」與「優先加強社區
支援」兩種應對方向的優點與限制，並提出短期及長期的改善建議。請以香港的
實際情況作答。

建議字數：1,000至1,200字。
考試時間：75分鐘。
""",

    "guide": """
【建議中心論點】

面對極端天氣，香港應同時提升基建承受能力及社區應變能力，建立兼顧預防、
應變和復原的制度，並特別關注弱勢群體的需要。

【第一部分：問題背景】

極端天氣涉及公共安全、經濟活動、交通運作、樓宇安全及社會公平。香港作為
高密度城市，極端天氣對城市運作的影響尤為顯著。

【第二部分：社會影響】

一、戶外工作者面對中暑及其他健康風險。
二、長者、獨居人士及低收入家庭缺乏足夠支援。
三、交通中斷影響上班、上學及緊急服務。
四、基建維修及緊急應變增加公共開支。
五、居住在劏房或不適切居所的人士更為脆弱。

【第三部分：政策比較】

大型基建：
優點：效益較長遠；能減少重複發生的經濟損失及人命傷亡；可從根本上提升
城市抵禦能力。
限制：成本高昂；施工時間長；未必能即時回應社區的實際需要。

社區支援：
優點：可較快回應市民需要；有助提升社區應變能力；能針對弱勢群體。
限制：若缺乏基建的長期配合，難以從根本上減低風險；資源及協調要求較高。

【第四部分：短期建議】

1. 改善跨部門資訊發布機制。
2. 加強社區中心及臨時避暑／避寒中心服務。
3. 制訂清晰的工作及公共服務應變安排。
4. 主動關顧有特殊需要的居民，包括長者、獨居人士及殘疾人士。
5. 加強戶外工作者的職業安全及健康保障。
6. 檢討極端天氣下的交通及緊急服務安排。

【第五部分：長期建議】

1. 改善排水設施及加固斜坡。
2. 增加城市綠化及遮蔭設施。
3. 把氣候風險納入城市規劃及樓宇設計。
4. 提升樓宇抗風及抗熱能力。
5. 定期檢討基建及社區應變能力。
6. 加強公眾教育及社區演練。

【第六部分：成效評估】

比較服務中斷時間、社區支援覆蓋率、事故數目、復原所需時間、弱勢群體
受助比例及政策成本效益。

【結論】

政府應採取長短期措施並行的策略，確保城市發展能夠適應不同的氣候挑戰，
並特別關注弱勢群體的需要。
""",
}

# ============================================================
# B5 — ENGLISH ESSAY
# ============================================================

B_ENGLISH_ESSAY = {

    "title": "Tourism Development, Overtourism and Residents' Quality of Life",

    "minutes": 75,

    "prompt": """
Hong Kong has long been one of the world's most popular tourist destinations,
attracting visitors for its shopping, dining, culture, natural scenery and
theme parks. Tourism supports employment across the retail, hospitality,
transport and food and beverage sectors, and contributes significantly to the
local economy. Following the reopening of borders after the COVID-19 pandemic,
visitor numbers have rebounded, and the Government has introduced various
initiatives to promote tourism and attract international events.

However, the concentration of visitors in particular neighbourhoods has raised
concerns about overtourism. Residents in popular districts have complained
about congestion on public transport, queues at restaurants, noise, litter and
pressure on public facilities. Some local businesses have benefited, while
others — particularly small shops serving local customers — have been displaced
by businesses catering to visitors. Concerns have also been raised about the
environmental impact of tourism, including waste generation and strain on
infrastructure.

These concerns have prompted debate about how Hong Kong should manage tourism
development. Some argue that Hong Kong should continue to attract as many
visitors as possible, since tourism is a vital source of revenue and
employment. Others argue that the focus should shift from visitor numbers to
visitor quality — attracting higher-spending visitors, encouraging visitors to
explore beyond traditional tourist districts, and managing visitor flows more
effectively.

Additional issues include the distribution of tourism benefits across
districts, the role of residents in decision-making about tourism activities
in their neighbourhoods, the coordination of transport and public facilities
during peak periods, and the environmental sustainability of tourism. There
have also been calls for better data collection on visitor flows, spending
patterns and resident satisfaction, so that tourism policy can be
evidence-based.

Write an essay examining how Hong Kong can promote tourism while protecting the
interests and quality of life of local communities. Discuss the economic
benefits and social and environmental challenges of tourism development, and
recommend practical measures to achieve a more sustainable balance. Your
recommendations should be specific, feasible and proportionate.

Suggested length: 700–900 words.
Time allowed: 75 minutes.
""",

    "guide": """
SUGGESTED CENTRAL ARGUMENT

Hong Kong should move beyond a narrow emphasis on visitor numbers and develop
a tourism strategy that creates economic value without imposing
disproportionate costs on local communities. Tourism policy should be
evidence-based, consultative and attentive to the distribution of benefits
and costs.

1. INTRODUCTION

Explain why economic development and residents' quality of life should be
considered together. Establish that tourism is a significant economic sector
but also a source of social and environmental pressure.

2. ECONOMIC BENEFITS

- Employment opportunities across retail, hospitality, transport and food
  and beverage sectors.
- Revenue for local businesses.
- Cultural exchange and international exposure.
- Opportunities for district-level economic development.
- Support for the convention, exhibition and events sectors.

3. SOCIAL AND ENVIRONMENTAL CHALLENGES

- Congestion in popular neighbourhoods.
- Pressure on transport and public facilities.
- Noise and litter.
- Displacement of small shops serving local customers.
- Environmental impact, including waste generation.
- Uneven distribution of economic benefits across districts.
- Limited role of residents in decision-making about tourism activities.

4. RECOMMENDATIONS

- Develop alternative attractions outside traditional tourist districts.
- Encourage visitors to travel at less congested times and to explore
  beyond popular areas.
- Consult residents before introducing tourism activities in residential
  neighbourhoods.
- Coordinate transport, cleaning and public facilities during peak periods.
- Support local businesses and encourage responsible visitor behaviour.
- Collect better data on visitor flows, spending patterns and resident
  satisfaction.
- Publish regular tourism impact reports.

5. IMPLEMENTATION AND EVALUATION

Pilot measures in selected districts before expansion. Monitor visitor
spending, resident satisfaction, traffic conditions, complaints and
environmental impact.

6. CONCLUSION

The objective should be sustainable economic value rather than visitor numbers
alone. Tourism policy should balance economic benefits, community interests
and environmental sustainability.

USEFUL EXPRESSIONS

- sustainable tourism development
- stakeholder consultation
- community engagement
- carrying capacity
- geographical distribution of visitors
- long-term economic benefits
- evidence-based tourism policy
- visitor flow management
- resident satisfaction indicators
""",
}


# ============================================================
# PAPER BUILDERS
# ============================================================

def mc(title, passage, items):

    return {
        "title": title,
        "type": "mc",
        "minutes": 45,
        "passage": passage.strip(),
        "questions": items,
    }


def essay(data, language):

    return {
        **data,
        "type": "essay",
        "language": language,
        "minutes": data.get("minutes", 60),
    }

# ============================================================
# COMPLETE EXAMINATION REGISTRATION
# ============================================================

PAPERS = {

    "A1": mc(
        "英文運用 Use of English",
        A_EN_PASSAGE,
        A_EN
    ),

    "A2": mc(
        "中文運用",
        A_ZH_PASSAGE,
        A_ZH
    ),

    "A3": mc(
        "能力傾向測試 Aptitude Test",
        A_APT_PASSAGE,
        A_APT
    ),

    "A4": essay(
        A_CHINESE_ESSAY,
        "zh"
    ),

    "A5": essay(
        A_ENGLISH_ESSAY,
        "en"
    ),

    "B1": mc(
        "英文運用 Use of English",
        B_EN_PASSAGE,
        B_EN
    ),

    "B2": mc(
        "中文運用",
        B_ZH_PASSAGE,
        B_ZH
    ),

    "B3": mc(
        "能力傾向測試 Aptitude Test",
        B_APT_PASSAGE,
        B_APT
    ),

    "B4": essay(
        B_CHINESE_ESSAY,
        "zh"
    ),

    "B5": essay(
        B_ENGLISH_ESSAY,
        "en"
    ),

}


# ============================================================
# AUTOMATIC VALIDATION
# ============================================================

def validate_bank():

    expected = {
        "A1", "A2", "A3", "A4", "A5",
        "B1", "B2", "B3", "B4", "B5"
    }

    if set(PAPERS) != expected:

        raise ValueError(
            "Examination registration incomplete."
        )

    total_mc = 0

    total_essays = 0

    for key, paper in PAPERS.items():

        if paper["type"] == "mc":

            count = len(paper["questions"])

            if count != 30:

                raise ValueError(
                    key
                    + ": Expected 30 questions, found "
                    + str(count)
                )

            total_mc += count

            seen = set()

            for item in paper["questions"]:

                if len(item["options"]) != 4:

                    raise ValueError(
                        key + ": Invalid option count."
                    )

                if len(set(item["options"])) != 4:

                    raise ValueError(
                        key + ": Duplicate options."
                    )

                if item["correct"] not in range(4):

                    raise ValueError(
                        key + ": Invalid correct answer."
                    )

                if not item["question"].strip():

                    raise ValueError(
                        key + ": Empty question."
                    )

                if not item["explanation"].strip():

                    raise ValueError(
                        key + ": Empty explanation."
                    )

                if item["question"] in seen:

                    raise ValueError(
                        key + ": Duplicate question."
                    )

                seen.add(item["question"])

        elif paper["type"] == "essay":

            total_essays += 1

            if not paper["prompt"].strip():

                raise ValueError(
                    key + ": Empty essay question."
                )

            if not paper["guide"].strip():

                raise ValueError(
                    key + ": Empty essay guidance."
                )

        else:

            raise ValueError(
                "Unknown examination type."
            )

    if total_mc != 180:

        raise ValueError(
            "Expected 180 multiple-choice questions."
        )

    if total_essays != 4:

        raise ValueError(
            "Expected four essay questions."
        )

    return True


validate_bank()


# ============================================================
# TERMINAL VALIDATION REPORT
# ============================================================




# ============================================================
# IO WRITTEN EXAMINATION ENGINE
# ============================================================

import json
import math
import re
import time

from flask import (
    abort,
    request,
    redirect,
    flash,
)



def install_written_exam(
    app,
    db,
    one,
    all_rows,
    page,
    require_user,
    require_admin,
    is_admin,
    paid,
):

    # ========================================================
    # DATABASE
    # ========================================================

    with app.app_context():

        conn = db()

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS written_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                uid INTEGER NOT NULL
                    REFERENCES users(id),

                paper TEXT NOT NULL,

                paper_type TEXT NOT NULL,

                started REAL NOT NULL,

                deadline REAL NOT NULL,

                submitted REAL,

                answers TEXT NOT NULL DEFAULT '{}',

                essay TEXT NOT NULL DEFAULT '',

                score INTEGER,

                maximum INTEGER NOT NULL,

                comment TEXT NOT NULL DEFAULT '',

                graded_by INTEGER REFERENCES users(id),

                graded_at REAL,

                snapshot TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS written_history_lookup
            ON written_attempts(uid, paper, started);

            CREATE UNIQUE INDEX IF NOT EXISTS written_one_active
            ON written_attempts(uid, paper)
            WHERE submitted IS NULL;
        """)

    # ========================================================
    # PERMISSIONS
    # ========================================================

    def written_user():

        u = require_user()

        if not is_admin(u) and not paid(
            u["id"],
            "written"
        ):
            abort(
                403,
                "請先購買IO模擬筆試套裝。"
            )

        return u

    def get_attempt(aid, uid):

        row = one(
            """
            SELECT *
            FROM written_attempts
            WHERE id=? AND uid=?
            """,
            (aid, uid)
        )

        if not row:
            abort(404, "找不到考試紀錄。")

        return row

    # ========================================================
    # MARKING
    # ========================================================

    def calculate_score(paper, answers):

        return sum(
            1
            for index, q in enumerate(paper["questions"])
            if answers.get(str(index)) == q["correct"]
        )

    def finalize(row, now):

        if row["submitted"] is not None:
            return

        paper = json.loads(row["snapshot"])

        score = None

        if paper["type"] == "mc":

            answers = json.loads(row["answers"])

            score = calculate_score(
                paper,
                answers
            )

        db().execute(
            """
            UPDATE written_attempts
            SET submitted=?,
                score=?
            WHERE id=?
            AND submitted IS NULL
            """,
            (
                min(now, row["deadline"]),
                score,
                row["id"]
            )
        )

    def finish_expired(uid):

        now = time.time()

        with db():

            db().execute("BEGIN IMMEDIATE")

            expired = all_rows(
                """
                SELECT *
                FROM written_attempts
                WHERE uid=?
                AND submitted IS NULL
                AND deadline<=?
                """,
                (uid, now)
            )

            for row in expired:
                finalize(row, now)

    # ========================================================
    # DASHBOARD
    # ========================================================

    @app.get("/written")
    def written_home():

        u = require_user()

        unlocked = (
            is_admin(u)
            or paid(u["id"], "written")
        )

        if not unlocked:

            return page("""
            <section class="hero">
                <h1>IO 入境事務主任模擬筆試</h1>
                <p>
                    兩套完整模擬試卷，全面練習
                    中英文運用、推理能力及時事寫作。
                </p>
            </section>

            <div class="grid">
                <div class="stat">
                    <strong>10</strong>份模擬試卷
                </div>

                <div class="stat">
                    <strong>180</strong>條選擇題
                </div>

                <div class="stat">
                    <strong>4</strong>篇中英文寫作
                </div>
            </div>

            <article>
                <h2>IO 模擬筆試套裝</h2>

                <p class="price">HK$200.00</p>

                <ul>
                    <li>Mock Examination Set A</li>
                    <li>Mock Examination Set B</li>
                    <li>選擇題自動評分</li>
                    <li>答案及重點解析</li>
                    <li>中英文寫作分析框架</li>
                    <li>個人考試紀錄</li>
                    <li>無限次重新練習</li>
                </ul>

                <a class="btn" href="/pay/written">
                    購買模擬筆試
                </a>

                <p>
                    <small>
                        筆試與面試為獨立產品。
                        本套裝不包括模擬面試。
                    </small>
                </p>
            </article>
            """)

        finish_expired(u["id"])

        history = all_rows(
            """
            SELECT id,paper,started,submitted,
                   score,maximum,paper_type
            FROM written_attempts
            WHERE uid=?
            ORDER BY id DESC
            LIMIT 100
            """,
            (u["id"],)
        )

        active = {
            row["paper"]: row["id"]
            for row in all_rows(
                """
                SELECT id,paper
                FROM written_attempts
                WHERE uid=?
                AND submitted IS NULL
                """,
                (u["id"],)
            )
        }

        best = {}

        for row in all_rows(
            """
            SELECT paper,MAX(score) AS best_score
            FROM written_attempts
            WHERE uid=?
            AND score IS NOT NULL
            GROUP BY paper
            """,
            (u["id"],)
        ):
            best[row["paper"]] = row["best_score"]

        return page("""
        <section class="hero">
            <h1>📝 IO 模擬筆試中心</h1>
            <p>Immigration Officer Written Examination</p>
            <small>
                已開通 · 無限次練習
            </small>
        </section>

        <div class="grid">
            <div class="stat">
                <strong>2</strong>套模擬考試
            </div>
            <div class="stat">
                <strong>10</strong>份試卷
            </div>
            <div class="stat">
                <strong>180</strong>條選擇題
            </div>
        </div>

        <div class="notice warning">
            考試開始後將持續計時。
            離開頁面或重新整理不會重設時間。
            請確認答案已成功儲存。
        </div>

        {% for group in ['A','B'] %}

            <article>
                <h2>Mock Examination · Set {{ group }}</h2>

                {% for key,p in papers.items() %}

                    {% if key.startswith(group) %}

                    <div style="
                        border:1px solid #d5e4df;
                        border-radius:12px;
                        padding:18px;
                        margin:15px 0;
                    ">

                        <h3>{{ key }} · {{ p.title }}</h3>

                        <p>
                            ⏱ {{ p.minutes }} 分鐘
                            ·
                            {% if p.type=='mc' %}
                                30條選擇題
                            {% else %}
                                1條寫作題
                            {% endif %}
                        </p>

                        {% if key in best %}
                            <p class="score">
                                最高分：
                                {{ best[key] }} /
                                {{ 30 if p.type=='mc' else 100 }}
                            </p>
                        {% endif %}

                        {% if key in active %}
                            <a class="btn"
                               href="/written/attempt/{{ active[key] }}">
                                繼續考試
                            </a>
                        {% else %}
                            <form method="post"
                                  action="/written/start/{{ key }}"
                                  onsubmit="return confirm('確定開始計時考試？')">

                                {{ token() }}

                                <button>開始考試</button>
                            </form>
                        {% endif %}

                    </div>

                    {% endif %}

                {% endfor %}

            </article>

        {% endfor %}

        <article>
            <h2>📊 我的考試紀錄</h2>

            <div class="table-wrap">
                <table>
                    <tr>
                        <th>試卷</th>
                        <th>日期</th>
                        <th>成績</th>
                        <th>操作</th>
                    </tr>

                    {% for r in history %}
                    <tr>
                        <td>{{ r.paper }}</td>

                        <td>{{ r.started|hktime }}</td>

                        <td>
                            {% if r.submitted is none %}
                                進行中
                            {% elif r.score is none %}
                                等候批改
                            {% else %}
                                {{ r.score }}/{{ r.maximum }}
                            {% endif %}
                        </td>

                        <td>
                            <a href="/written/attempt/{{ r.id }}">
                                查看
                            </a>
                        </td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="4">尚未開始考試。</td>
                    </tr>
                    {% endfor %}

                </table>
            </div>
        </article>

        <a class="btn secondary" href="/">返回首頁</a>
        """,
            papers=PAPERS,
            history=history,
            active=active,
            best=best
        )

    # ========================================================
    # START PAPER
    # ========================================================

    @app.post("/written/start/<key>")
    def written_start(key):

        u = written_user()

        if key not in PAPERS:
            abort(404)

        paper = PAPERS[key]

        with db():

            db().execute("BEGIN IMMEDIATE")

            now = time.time()

            existing = one(
                """
                SELECT *
                FROM written_attempts
                WHERE uid=?
                AND paper=?
                AND submitted IS NULL
                """,
                (u["id"], key)
            )

            if existing:

                if existing["deadline"] > now:

                    return redirect(
                        f"/written/attempt/{existing['id']}",
                        303
                    )

                finalize(existing, now)

            deadline = now + paper["minutes"] * 60

            cursor = db().execute(
                """
                INSERT INTO written_attempts(
                    uid,
                    paper,
                    paper_type,
                    started,
                    deadline,
                    maximum,
                    snapshot
                )
                VALUES (?,?,?,?,?,?,?)
                """,
                (
                    u["id"],
                    key,
                    paper["type"],
                    now,
                    deadline,
                    30 if paper["type"] == "mc" else 100,
                    json.dumps(
                        paper,
                        ensure_ascii=False
                    )
                )
            )

            aid = cursor.lastrowid

        return redirect(
            f"/written/attempt/{aid}",
            303
        )

    # ========================================================
    # SAVE OR SUBMIT
    # ========================================================

    @app.post("/written/attempt/<int:aid>/save")
    def written_save(aid):

        u = written_user()

        submit = request.form.get("submit") == "1"

        with db():

            db().execute("BEGIN IMMEDIATE")

            row = get_attempt(aid, u["id"])

            now = time.time()

            if row["submitted"] is not None:

                if submit:
                    return redirect(
                        f"/written/attempt/{aid}",
                        303
                    )

                return {"finished": True}

            if now >= row["deadline"]:

                finalize(row, now)

                if submit:
                    return redirect(
                        f"/written/attempt/{aid}",
                        303
                    )

                return {
                    "finished": True,
                    "expired": True
                }

            paper = json.loads(row["snapshot"])

            if paper["type"] == "mc":

                answers = {}

                for index, q in enumerate(
                    paper["questions"]
                ):

                    value = request.form.get(
                        f"q{index}"
                    )

                    if value is None:
                        continue

                    if value not in ("0", "1", "2", "3"):
                        abort(400, "答案格式不正確。")

                    answers[str(index)] = int(value)

                db().execute(
                    """
                    UPDATE written_attempts
                    SET answers=?
                    WHERE id=?
                    """,
                    (
                        json.dumps(answers),
                        aid
                    )
                )

            else:

                essay = request.form.get("essay", "")

                if len(essay) > 20000:
                    abort(400, "文章超出儲存上限。")

                db().execute(
                    """
                    UPDATE written_attempts
                    SET essay=?
                    WHERE id=?
                    """,
                    (essay, aid)
                )

            if submit:

                updated = get_attempt(aid, u["id"])

                finalize(updated, now)

        if submit:

            return redirect(
                f"/written/attempt/{aid}",
                303
            )

        return {
            "saved": True,
            "finished": False
        }

    # ========================================================
    # EXAMINATION PAGE
    # ========================================================

    @app.get("/written/attempt/<int:aid>")
    def written_attempt(aid):

        u = written_user()

        finish_expired(u["id"])

        row = get_attempt(aid, u["id"])

        paper = json.loads(row["snapshot"])

        answers = json.loads(row["answers"])

        if row["submitted"] is not None:

            return written_result(
                row,
                paper,
                answers
            )

        remaining = max(
            0,
            math.ceil(
                row["deadline"] - time.time()
            )
        )

        # Only send the required public question fields.
        public_questions = [
            {
                "question": q["question"],
                "options": q["options"],
            }
            for q in paper.get("questions", [])
        ]

        return page("""
        <style>
        .exam-option{
            display:flex;
            align-items:flex-start;
            gap:12px;
            padding:13px;
            border:1px solid #d5e4df;
            border-radius:10px;
            cursor:pointer;
            background:#fafdfc;
        }

        .exam-option:hover{
            background:#e8f3ef;
        }

        .exam-option:has(input:checked){
            background:#d7f3e7;
            border-color:#10665c;
        }

        .exam-option input[type=radio]{
            width:auto !important;
            margin-top:7px;
            flex-shrink:0;
            accent-color:#10665c;
        }

        .exam-progress{
            height:8px;
            background:#d5e4df;
            border-radius:6px;
            margin:12px 0;
            overflow:hidden;
        }

        #progress-inner{
            height:100%;
            background:#18a67f;
            width:0%;
        }
        </style>

        <div class="timer">
            <span>{{ key }} · {{ title }}</span>
            <b id="exam-clock">--:--</b>
            <span id="save-state">等待作答</span>
        </div>

        <article>
            <h1>{{ title }}</h1>

            <p>考試時間：{{ minutes }}分鐘</p>

            {% if kind=="mc" %}
                <p id="answered">已作答 0 / 30</p>

                <div class="exam-progress">
                    <div id="progress-inner"></div>
                </div>

                <p>
                    每題只可選擇一個答案。
                    答錯不倒扣分。
                </p>
            {% else %}
                <p>
                    請以完整文章作答。
                    提交後可以查看分析框架。
                </p>
            {% endif %}

            <small>
                系統會自動儲存答案。
                時間結束後，以伺服器最後成功儲存的答案為準。
            </small>
        </article>

        {% if passage %}
        <article>
            <h2>閱讀材料／答題資料</h2>
            <div class="pre">{{ passage }}</div>
        </article>
        {% endif %}

        <form id="exam-form"
              method="post"
              action="/written/attempt/{{ aid }}/save">

            {{ token() }}

            {% if kind=="mc" %}

                {% for q in questions %}

                    {% set idx=loop.index0 %}

                    <article id="question-{{ idx }}">

                        <h3>
                            {{ loop.index }}.
                            {{ q.question }}
                        </h3>

                        {% for option in q.options %}

                            <label class="exam-option">

                                <input
                                    type="radio"
                                    name="q{{ idx }}"
                                    value="{{ loop.index0 }}"
                                    {% if answers.get(idx|string)
                                        == loop.index0 %}
                                        checked
                                    {% endif %}
                                >

                                <span>
                                    <b>{{ "ABCD"[loop.index0] }}.</b>
                                    {{ option }}
                                </span>

                            </label>

                        {% endfor %}

                    </article>

                {% endfor %}

            {% else %}

                <article>
                    <h2>寫作題目</h2>
                    <div class="pre">{{ prompt }}</div>
                </article>

                <article>
                    <h2>你的文章</h2>

                    <textarea
                        id="essay"
                        name="essay"
                        maxlength="20000"
                        rows="28"
                        placeholder="請在此輸入文章……"
                    >{{ essay }}</textarea>

                    <p id="word-count" class="score"></p>

                </article>

            {% endif %}

            <article>
                <button type="button" id="save-now">
                    儲存答案
                </button>

                <button type="submit"
                        name="submit"
                        value="1"
                        class="danger">
                    確定交卷
                </button>

                <p>
                    <small>
                        交卷後將不能修改答案。
                    </small>
                </p>
            </article>

        </form>

        <script>
        (() => {

            const form = document.getElementById("exam-form");
            const clock = document.getElementById("exam-clock");
            const state = document.getElementById("save-state");

            const originallyLeft = {{ remaining }};
            const started = Date.now();

            let dirty = false;
            let saving = false;
            let submitting = false;
            let revision = 0;

            const essay = document.getElementById("essay");

            function updateProgress(){

                if(essay){

                    const value = essay.value.trim();

                    let count = 0;

                    {% if language=="zh" %}

                    count = (
                        value.match(/[\\u3400-\\u9fff]/g) || []
                    ).length;

                    document.getElementById(
                        "word-count"
                    ).textContent = "中文字數：" + count;

                    {% else %}

                    count = value
                        ? value.split(/\\s+/).length
                        : 0;

                    document.getElementById(
                        "word-count"
                    ).textContent = "Word count: " + count;

                    {% endif %}

                }else{

                    const n = form.querySelectorAll(
                        'input[type=radio]:checked'
                    ).length;

                    document.getElementById(
                        "answered"
                    ).textContent = "已作答 " + n + " / 30";

                    document.getElementById(
                        "progress-inner"
                    ).style.width = (n/30*100) + "%";
                }
            }

            async function save(){

                if(saving || submitting || !dirty){
                    return;
                }

                saving = true;

                const currentRevision = revision;

                state.textContent = "儲存中…";

                try{

                    const response = await fetch(
                        form.action,
                        {
                            method:"POST",
                            body:new FormData(form),
                            credentials:"same-origin"
                        }
                    );

                    if(!response.ok){
                        throw new Error("Save failed");
                    }

                    const result = await response.json();

                    if(result.finished){
                        window.location.reload();
                        return;
                    }

                    if(currentRevision === revision){
                        dirty = false;
                        state.textContent = "已儲存 ✓";
                    }else{
                        state.textContent = "尚有修改";
                    }

                }catch(error){

                    state.textContent = "儲存失敗，正在重試";

                }finally{

                    saving = false;

                }
            }

            form.addEventListener("input",()=>{

                dirty = true;
                revision++;

                state.textContent = "尚未儲存";

                updateProgress();

                if(!essay){
                    save();
                }

            });

            document.getElementById(
                "save-now"
            ).addEventListener("click",()=>{

                dirty = true;
                save();

            });

            form.addEventListener("submit",event=>{

                if(!confirm("確定交卷？交卷後不能修改答案。")){
                    event.preventDefault();
                    return;
                }

                submitting = true;

            });

            function tick(){

                const elapsed = Math.floor(
                    (Date.now()-started)/1000
                );

                const left = Math.max(
                    0,
                    originallyLeft-elapsed
                );

                const minutes = Math.floor(left/60);

                const seconds = String(
                    left%60
                ).padStart(2,"0");

                clock.textContent = minutes + ":" + seconds;

                if(left<=300){
                    clock.style.color="#ffcf8b";
                }

                if(left<=15 && dirty){
                    save();
                }

                if(left<=0 && !submitting){

                    submitting = true;

                    window.location.reload();

                }
            }

            updateProgress();

            tick();

            setInterval(tick,500);

            setInterval(save,3000);

            window.addEventListener("beforeunload",event=>{

                if(dirty && !submitting){

                    event.preventDefault();

                    event.returnValue="";

                }

            });

        })();
        </script>
        """,
            aid=aid,
            key=row["paper"],
            title=paper["title"],
            kind=paper["type"],
            minutes=paper["minutes"],
            remaining=remaining,
            passage=paper.get("passage", ""),
            questions=public_questions,
            answers=answers,
            essay=row["essay"],
            prompt=paper.get("prompt", ""),
            language=paper.get("language", "")
        )

    # ========================================================
    # RESULTS AND ANSWER EXPLANATIONS
    # ========================================================

    def written_result(row, paper, answers):

        percentage = None

        if row["score"] is not None:

            percentage = round(
                row["score"] / row["maximum"] * 100,
                1
            )

        return page("""
        <section class="hero">
            <h1>考試成績及試卷回顧</h1>
            <p>{{ row.paper }} · {{ paper.title }}</p>
        </section>

        <article>

            {% if row.score is not none %}

                <div class="grid">
                    <div class="stat">
                        <strong>
                            {{ row.score }}/{{ row.maximum }}
                        </strong>
                        得分
                    </div>

                    <div class="stat">
                        <strong>{{ percentage }}%</strong>
                        百分比
                    </div>
                </div>

            {% else %}

                <div class="notice">
                    文章已提交，等待管理員批改。
                </div>

            {% endif %}

            <p>交卷時間：{{ row.submitted|hktime }}</p>

            <small>
                本平台分數並非官方CRE成績或合格標準。
            </small>

        </article>

        {% if paper.type=="mc" %}

            <article>
                <h2>閱讀材料／答題資料</h2>
                <div class="pre">{{ paper.passage }}</div>
            </article>

            {% for q in paper.questions %}

                {% set idx=loop.index0 %}
                {% set selected=answers.get(idx|string) %}

                <article>

                    <h3>
                        {{ loop.index }}.
                        {{ q.question }}
                    </h3>

                    {% if selected==q.correct %}

                        <div class="notice">
                            ✅ 答對
                        </div>

                    {% elif selected is none %}

                        <div class="notice warning">
                            未作答
                        </div>

                    {% else %}

                        <div class="notice warning">
                            ❌ 答錯
                        </div>

                    {% endif %}

                    {% for option in q.options %}

                        <p style="
                            padding:12px;
                            border-radius:8px;
                            background:
                            {% if loop.index0==q.correct %}
                                #d7f3e7
                            {% elif loop.index0==selected %}
                                #ffe2e2
                            {% else %}
                                #f4f7f6
                            {% endif %};
                        ">

                            <b>{{ "ABCD"[loop.index0] }}.</b>

                            {{ option }}

                            {% if loop.index0==q.correct %}
                                ✓ 正確答案
                            {% endif %}

                            {% if loop.index0==selected %}
                                （你的答案）
                            {% endif %}

                        </p>

                    {% endfor %}

                    <details>
                        <summary>答案解析</summary>
                        <p>{{ q.explanation }}</p>
                    </details>

                </article>

            {% endfor %}

        {% else %}

            <article>
                <h2>寫作題目</h2>
                <div class="pre">{{ paper.prompt }}</div>
            </article>

            <article>
                <h2>你的文章</h2>
                <div class="pre">{{ row.essay }}</div>
            </article>

            <article>
                <h2>參考分析及寫作框架</h2>
                <div class="pre">{{ paper.guide }}</div>
            </article>

            <article>
                <h2>建議評分準則</h2>

                <table>
                    <tr><th>項目</th><th>分數</th></tr>
                    <tr><td>內容及切題程度</td><td>25</td></tr>
                    <tr><td>分析及批判性思考</td><td>25</td></tr>
                    <tr><td>建議及可行性</td><td>20</td></tr>
                    <tr><td>文章結構及組織</td><td>15</td></tr>
                    <tr><td>語文表達及準確性</td><td>15</td></tr>
                    <tr><th>總分</th><th>100</th></tr>
                </table>

                <small>以上為本平台自訂練習評分準則。</small>
            </article>

            {% if row.comment %}
            <article>
                <h2>管理員評語</h2>
                <p class="pre">{{ row.comment }}</p>
            </article>
            {% endif %}

        {% endif %}

        <article>
            {{ action(
                '/written/start/' ~ row.paper,
                '重新練習此試卷'
            ) }}

            <a class="btn secondary" href="/written">
                返回筆試中心
            </a>
        </article>
        """,
            row=row,
            paper=paper,
            answers=answers,
            percentage=percentage
        )

    # ========================================================
    # ADMINISTRATOR ESSAY MARKING
    # ========================================================

    @app.get("/admin/written")
    def admin_written():

        require_admin()

        with db():

            db().execute("BEGIN IMMEDIATE")

            now = time.time()

            for expired in all_rows(
                """
                SELECT *
                FROM written_attempts
                WHERE submitted IS NULL
                AND deadline<=?
                """,
                (now,)
            ):
                finalize(expired, now)

        rows = all_rows(
            """
            SELECT w.*,u.name AS username
            FROM written_attempts w
            JOIN users u ON u.id=w.uid
            WHERE w.paper_type='essay'
            AND w.submitted IS NOT NULL
            ORDER BY
                CASE WHEN w.score IS NULL THEN 0 ELSE 1 END,
                w.submitted DESC
            LIMIT 300
            """
        )

        records = []

        for row in rows:

            item = dict(row)

            snapshot = json.loads(item["snapshot"])

            item["title"] = snapshot["title"]

            item["prompt"] = snapshot["prompt"]

            item["guide"] = snapshot["guide"]

            records.append(item)

        return page("""
        <h1>📝 筆試作文批改</h1>

        <a href="/admin">← 返回管理介面</a>

        {% for r in rows %}

        <article>

            <small>
                {{ r.username }} ·
                {{ r.submitted|hktime }}
            </small>

            <h2>{{ r.paper }} · {{ r.title }}</h2>

            <details>
                <summary>查看題目</summary>
                <div class="pre">{{ r.prompt }}</div>
            </details>

            <details>
                <summary>參考分析框架</summary>
                <div class="pre">{{ r.guide }}</div>
            </details>

            <h3>考生文章</h3>

            <div class="pre">{{ r.essay }}</div>

            <hr>

            <form method="post"
                  action="/admin/written/{{ r.id }}/grade">

                {{ token() }}

                <label>
                    分數（0至100）

                    <input type="number"
                        name="score"
                        min="0"
                        max="100"
                        value="{{ r.score if r.score is not none else '' }}"
                        required>
                </label>

                <label>
                    評語及改善建議

                    <textarea name="comment"
                        rows="8"
                        maxlength="8000">{{ r.comment }}</textarea>
                </label>

                <button>儲存評分及評語</button>

            </form>

        </article>

        {% else %}

        <article>暫時沒有已提交的文章。</article>

        {% endfor %}
        """,
            rows=records
        )

    @app.post("/admin/written/<int:aid>/grade")
    def admin_written_grade(aid):

        admin = require_admin()

        score = request.form.get(
            "score",
            type=int
        )

        if score is None or not 0 <= score <= 100:
            abort(400, "分數必須為0至100。")

        comment = request.form.get(
            "comment", ""
        ).strip()[:8000]

        with db():

            result = db().execute(
                """
                UPDATE written_attempts

                SET score=?,
                    comment=?,
                    graded_by=?,
                    graded_at=?

                WHERE id=?
                AND paper_type='essay'
                AND submitted IS NOT NULL
                """,
                (
                    score,
                    comment,
                    admin["id"],
                    time.time(),
                    aid
                )
            )

            if result.rowcount != 1:
                abort(404)

        flash("作文評分已成功儲存。")

        return redirect("/admin/written", 303)


# ============================================================
# payment_v4.py
# IO WRITTEN AND INTERVIEW PLATFORM
# Independent product payment system
# ============================================================

import secrets
import time

from pathlib import Path

import stripe

from flask import (
    abort,
    flash,
    redirect,
    request,
)



# ============================================================
# PAYMENT PERMISSIONS
# ============================================================

def product_paid(one, uid, product="interview"):

    if product not in PRODUCTS:
        return False

    return one(
        """
        SELECT 1
        FROM orders
        WHERE uid=?
          AND product=?
          AND paid=1
        LIMIT 1
        """,
        (uid, product)
    ) is not None


def product_pending(one, uid, product="interview"):

    if product not in PRODUCTS:
        return False

    return one(
        """
        SELECT 1
        FROM payment_proofs
        WHERE uid=?
          AND product=?
          AND status='pending'
        LIMIT 1
        """,
        (uid, product)
    ) is not None


# ============================================================
# REGISTER PAYMENT ROUTES
# ============================================================

def install_payments(
    app,
    db,
    one,
    all_rows,
    page,
    require_user,
    require_admin,
    paid,
    setting,
    save_upload,
    notify_admin_payment,
    proof_dir,
    base_url,
    stripe_enabled,
    webhook_secret,
    live,
):

    def get_item(product):

        if product not in PRODUCTS:

            abort(
                404,
                "找不到指定產品。"
            )

        return PRODUCTS[product]

    def pending(uid, product):

        return product_pending(
            one,
            uid,
            product
        )

    # ========================================================
    # PAYMENT PAGE
    # ========================================================

    @app.get("/pay")
    @app.get("/pay/<product>")
    def pay_page(product="interview"):

        u = require_user()

        uid = u["id"]

        item = get_item(product)

        if paid(uid, product):

            return redirect(
                item["destination"],
                303
            )

        proofs = all_rows(
            """
            SELECT *
            FROM payment_proofs
            WHERE uid=?
              AND product=?
            ORDER BY created DESC
            """,
            (uid, product)
        )

        return page("""
        <section class="hero">

            <small>
                IO EXAM PREPARATION
            </small>

            <h1>購買練習通行證</h1>

            <p>{{ item.name }}</p>

        </section>

        <article>

            <h2>{{ item.name }}</h2>

            <div class="price">
                HK${{ price }}
            </div>

            <p>一次付款 · 無限次練習</p>

            <p>{{ item.description }}</p>

            {% if product == 'written' %}

                <ul>
                    <li>2套完整模擬試卷</li>
                    <li>10份獨立考試試卷</li>
                    <li>180條選擇題</li>
                    <li>4篇中英文寫作</li>
                    <li>自動計分</li>
                    <li>答案及重點分析</li>
                    <li>考試歷史紀錄</li>
                </ul>

                <div class="notice warning">

                    此產品只包括模擬筆試，
                    不包括模擬面試。

                </div>

            {% else %}

                <ul>
                    <li>六大面試範疇</li>
                    <li>28分鐘完整模擬面試</li>
                    <li>文字及錄音作答</li>
                    <li>參考答案</li>
                    <li>延伸追問</li>
                    <li>無限次重新抽題</li>
                </ul>

                <div class="notice warning">

                    此產品只包括模擬面試，
                    不包括模擬筆試。

                </div>

            {% endif %}

            {% if pending %}

                <div class="notice">

                    ⏳ 此產品已有付款證明等候審核。
                    請勿重複付款。

                </div>

            {% elif stripe_enabled %}

                <form method="post"
                      action="/buy/{{ product }}">

                    {{ token() }}

                    <button type="submit"
                            style="width:100%">

                        💳 信用卡付款 HK${{ price }}

                    </button>

                </form>

            {% endif %}

        </article>

        {% if not pending %}

        <article>

            <h2>轉數快 FPS</h2>

            <div class="notice">

                <b>購買產品：</b>
                {{ item.name }}

                <br>

                <b>應付金額：</b>
                HK${{ price }}

            </div>

            <p class="pre">{{ instructions }}</p>

            {% if qr %}

                <div style="text-align:center">

                    <img class="qr"
                         src="/payment-qr"
                         alt="FPS付款二維碼">

                </div>

            {% endif %}

            <div class="notice warning">

                請於付款前核對收款人、
                購買產品及付款金額。

            </div>

        </article>

        <article>

            <h2>上載付款證明</h2>

            <form method="post"
                  enctype="multipart/form-data"
                  action="/pay/proof/{{ product }}">

                {{ token() }}

                <label>

                    付款證明

                    <input type="file"
                           name="proof"
                           accept="image/jpeg,image/png,application/pdf"
                           required>

                </label>

                <label>

                    交易參考編號／備註

                    <input name="note"
                           maxlength="200">

                </label>

                <button style="width:100%">

                    提交付款證明

                </button>

            </form>

            <p>
                <small>
                    付款審核及開通程序可能需時最多24小時。
                </small>
            </p>

        </article>

        {% endif %}

        {% for p in proofs %}

        <article>

            <h3>付款紀錄 #{{ p.id }}</h3>

            <p>
                提交時間：{{ p.created|hktime }}
            </p>

            <p>
                產品：{{ item.name }}
            </p>

            <p>
                金額：HK${{ '%.2f' % (p.amount/100) }}
            </p>

            <p>
                狀態：

                {% if p.status == 'approved' %}

                    ✅ 已批准

                {% elif p.status == 'rejected' %}

                    ❌ 已拒絕

                {% else %}

                    ⏳ 等候審核

                {% endif %}
            </p>

            <a href="/pay/proof/{{ p.id }}">
                查看付款證明
            </a>

        </article>

        {% endfor %}

        <a href="/" class="btn secondary">

            返回首頁

        </a>

        """,
            item=item,
            product=product,
            price=f"{item['price']/100:.2f}",
            stripe_enabled=stripe_enabled,
            pending=pending(uid, product),
            proofs=proofs,
            instructions=setting("payment_instructions"),
            qr=setting("payment_qr")
        )

    # ========================================================
    # FPS PAYMENT UPLOAD
    # ========================================================

    @app.post("/pay/proof")
    @app.post("/pay/proof/<product>")
    def upload_proof(product="interview"):

        u = require_user()

        uid = u["id"]

        item = get_item(product)

        destination = f"/pay/{product}"

        if paid(uid, product):

            return redirect(
                item["destination"],
                303
            )

        if pending(uid, product):

            flash(
                "已有付款證明正在審核，請勿重複提交。"
            )

            return redirect(destination, 303)

        uploaded = request.files.get("proof")

        folder = proof_dir / str(uid)

        filename, mime = save_upload(
            uploaded,
            folder,
            {
                "image/png": "png",
                "image/jpeg": "jpg",
                "application/pdf": "pdf",
            }
        )

        note = request.form.get(
            "note", ""
        ).strip()[:200]

        proof_id = None

        try:

            with db():

                db().execute("BEGIN IMMEDIATE")

                if (
                    not paid(uid, product)
                    and not pending(uid, product)
                ):

                    cursor = db().execute(
                        """
                        INSERT INTO payment_proofs(
                            uid,
                            product,
                            filename,
                            original_name,
                            mime,
                            amount,
                            note,
                            status,
                            created
                        )

                        VALUES (?,?,?,?,?,?,?,'pending',?)
                        """,
                        (
                            uid,
                            product,
                            filename,
                            uploaded.filename[:200],
                            mime,
                            item["price"],
                            note,
                            time.time()
                        )
                    )

                    proof_id = cursor.lastrowid

        except Exception:

            (folder / filename).unlink(
                missing_ok=True
            )

            raise

        if proof_id is None:

            (folder / filename).unlink(
                missing_ok=True
            )

            flash("付款紀錄已更新。")

            return redirect(destination, 303)

        notify_admin_payment(
            uid=uid,
            amount=item["price"],
            product=product,
            payment_method="轉數快 FPS",
            reference=f"FPS-{proof_id}",
            notification_type="pending"
        )

        flash(
            f"✅ 「{item['name']}」付款證明已提交。"
        )

        return redirect(destination, 303)

    # ========================================================
    # STRIPE CHECKOUT
    # ========================================================

    @app.post("/buy")
    @app.post("/buy/<product>")
    def buy(product="interview"):

        u = require_user()

        uid = u["id"]

        item = get_item(product)

        if paid(uid, product):

            return redirect(
                item["destination"],
                303
            )

        if pending(uid, product):

            flash("此產品已有FPS付款證明等候審核。")

            return redirect(
                f"/pay/{product}",
                303
            )

        if not stripe_enabled:

            abort(
                503,
                "信用卡付款暫未開通。"
            )

        amount = item["price"]

        ref = secrets.token_hex(20)

        with db():

            db().execute(
                """
                INSERT INTO orders(
                    ref,
                    uid,
                    amount,
                    product
                )
                VALUES (?,?,?,?)
                """,
                (
                    ref,
                    uid,
                    amount,
                    product
                )
            )

        try:

            checkout = stripe.checkout.Session.create(

                mode="payment",

                payment_method_types=["card"],

                client_reference_id=ref,

                metadata={
                    "product": product,
                    "order_ref": ref,
                },

                line_items=[
                    {
                        "quantity": 1,

                        "price_data": {
                            "currency": "hkd",

                            "unit_amount": amount,

                            "product_data": {
                                "name": item["name"]
                            }
                        }
                    }
                ],

                success_url=(
                    base_url
                    + item["destination"]
                    + "?returned=1"
                ),

                cancel_url=(
                    base_url
                    + f"/pay/{product}"
                ),

                idempotency_key=ref
            )

            with db():

                db().execute(
                    """
                    UPDATE orders
                    SET checkout=?
                    WHERE ref=?
                    """,
                    (
                        checkout.id,
                        ref
                    )
                )

            return redirect(checkout.url, 303)

        except Exception:

            app.logger.exception(
                "Unable to create Stripe Checkout."
            )

            flash("信用卡付款暫時未能使用。")

            return redirect(
                f"/pay/{product}",
                303
            )

    # ========================================================
    # STRIPE WEBHOOK
    # ========================================================

    @app.post("/stripe/webhook")
    def webhook():

        if not stripe_enabled:

            return "", 503

        try:

            event = stripe.Webhook.construct_event(
                request.get_data(),
                request.headers.get(
                    "Stripe-Signature",
                    ""
                ),
                webhook_secret
            )

        except (
            ValueError,
            stripe.SignatureVerificationError
        ):

            return "Invalid webhook", 400

        if event["type"] not in (
            "checkout.session.completed",
            "checkout.session.async_payment_succeeded",
        ):

            return "", 200

        if event["livemode"] != live:

            return "", 200

        checkout = event["data"]["object"]

        if (
            checkout["mode"] != "payment"
            or checkout["payment_status"] != "paid"
            or checkout["currency"] != "hkd"
        ):

            return "", 200

        ref = checkout["client_reference_id"]

        order = one(
            """
            SELECT *
            FROM orders
            WHERE ref=?
            """,
            (ref,)
        )

        if not order:

            app.logger.warning(
                "Stripe order not found."
            )

            return "", 200

        if not order["checkout"]:

            return "Order pending", 503

        if (
            order["checkout"] != checkout["id"]
            or order["amount"] != checkout["amount_total"]
            or order["product"] not in PRODUCTS
        ):

            app.logger.error(
                "Stripe payment reconciliation mismatch."
            )

            return "Mismatch", 400

        metadata = checkout["metadata"] or {}

        if (
            "product" in metadata
            and metadata["product"] != order["product"]
        ):

            return "Product mismatch", 400

        with db():

            db().execute("BEGIN IMMEDIATE")

            result = db().execute(
                """
                UPDATE orders
                SET paid=1
                WHERE ref=?
                  AND checkout=?
                  AND amount=?
                  AND product=?
                  AND paid=0
                """,
                (
                    order["ref"],
                    checkout["id"],
                    checkout["amount_total"],
                    order["product"]
                )
            )

            newly_paid = result.rowcount == 1

        if newly_paid:

            notify_admin_payment(
                uid=order["uid"],
                amount=order["amount"],
                product=order["product"],
                payment_method="Stripe 信用卡付款",
                reference=order["ref"],
                notification_type="completed"
            )

        return "", 200

    # ========================================================
    # FPS ADMINISTRATOR REVIEW
    # ========================================================
# ========================================================
    # FPS ADMINISTRATOR PAYMENT REVIEW
    # AUTOMATIC CUSTOMER ACTIVATION EMAIL
    # ========================================================

    @app.post("/admin/payments/<int:pid>/<op>")
    def review_payment(pid, op):

        administrator = require_admin()

        new_ref = None

        customer_email_queued = False

        # ====================================================
        # DATABASE TRANSACTION
        # ====================================================

        with db():

            db().execute("BEGIN IMMEDIATE")

            row = one(
                """
                SELECT *
                FROM payment_proofs
                WHERE id=?
                """,
                (pid,)
            )

            if not row:

                abort(404, "找不到付款證明。")

            product = row["product"]

            if product not in PRODUCTS:

                abort(400, "付款產品不正確。")

            item = PRODUCTS[product]

            amount = row["amount"]

            uid = row["uid"]

            # ================================================
            # DELETE PAYMENT PROOF
            # ================================================

            if op == "delete":

                db().execute(
                    """
                    DELETE FROM payment_proofs
                    WHERE id=?
                    """,
                    (pid,)
                )

            # ================================================
            # APPROVE OR REJECT PAYMENT
            # ================================================

            elif op in ("approve", "reject"):

                if row["status"] != "pending":

                    abort(
                        409,
                        "此付款證明已經處理，請勿重複操作。"
                    )

                if op == "approve":

                    accepted_amounts = {
                        item["price"]
                    }

                    # Historical HK$99 interview payments.

                    if product == "interview":

                        accepted_amounts.add(9900)

                    if amount not in accepted_amounts:

                        abort(
                            400,
                            "付款金額與產品不符，請重新核對。"
                        )

                new_status = (
                    "approved"
                    if op == "approve"
                    else "rejected"
                )

                result = db().execute(
                    """
                    UPDATE payment_proofs

                    SET status=?,
                        reviewed_by=?,
                        reviewed_at=?

                    WHERE id=?

                    AND status='pending'
                    """,
                    (
                        new_status,
                        administrator["id"],
                        time.time(),
                        pid
                    )
                )

                if result.rowcount != 1:

                    abort(
                        409,
                        "付款紀錄已被更新，請重新整理。"
                    )

                # ============================================
                # ACTIVATE PURCHASED PRODUCT
                # ============================================

                if (
                    op == "approve"
                    and not paid(uid, product)
                ):

                    new_ref = (
                        "proof-"
                        + secrets.token_hex(12)
                    )

                    db().execute(
                        """
                        INSERT INTO orders(
                            ref,
                            uid,
                            amount,
                            product,
                            paid
                        )

                        VALUES (?,?,?,?,1)
                        """,
                        (
                            new_ref,
                            uid,
                            amount,
                            product
                        )
                    )

            else:

                abort(
                    400,
                    "付款操作不正確。"
                )

        # ====================================================
        # DATABASE COMMITTED SUCCESSFULLY
        # ====================================================

        # ====================================================
        # DELETE PHYSICAL PAYMENT FILE
        # ====================================================

        if op == "delete":

            path = (
                proof_dir
                / str(uid)
                / Path(row["filename"]).name
            )

            try:

                path.unlink(missing_ok=True)

            except OSError:

                app.logger.warning(
                    "[FPS] Unable to delete payment proof file."
                )

            flash("付款證明已成功刪除。")

            return redirect(
                "/admin/payments",
                303
            )

        # ====================================================
        # PAYMENT REJECTED
        # ====================================================

        if op == "reject":

            flash("付款證明已拒絕。")

            return redirect(
                "/admin/payments",
                303
            )

        # ====================================================
        # PRODUCT ALREADY ACTIVATED
        # ====================================================

        if new_ref is None:

            flash(
                "付款證明已批准，"
                "該用戶已有相關產品的使用權。"
            )

            return redirect(
                "/admin/payments",
                303
            )

        # ====================================================
        # AUTOMATIC CUSTOMER ACTIVATION EMAIL
        # ====================================================

        try:

            customer_email_queued = notify_customer_activation(
                reference=new_ref,
                payment_method="轉數快 FPS"
            )

            print(
                f"[CUSTOMER ACTIVATION EMAIL] "
                f"UID={uid} "
                f"Product={product} "
                f"Queued={customer_email_queued}",
                flush=True
            )

        except Exception as error:

            customer_email_queued = False

            app.logger.error(
                "[CUSTOMER EMAIL ERROR] "
                "UID=%s Product=%s Error=%s",
                uid,
                product,
                type(error).__name__
            )

        # ====================================================
        # EXISTING ADMINISTRATOR PAYMENT EMAIL
        # ====================================================

        try:

            notify_admin_payment(
                uid=uid,
                amount=amount,
                product=product,
                payment_method="轉數快 FPS（已核實）",
                reference=new_ref,
                notification_type="completed"
            )

        except Exception as error:

            app.logger.error(
                "[ADMIN PAYMENT EMAIL ERROR] "
                "UID=%s Product=%s Error=%s",
                uid,
                product,
                type(error).__name__
            )

        # ====================================================
        # SUCCESS LOG
        # ====================================================

        print(
            f"[FPS APPROVED] "
            f"UID={uid} "
            f"Product={product} "
            f"Amount=HK${amount / 100:.2f}",
            flush=True
        )

        # ====================================================
        # ADMINISTRATOR SUCCESS MESSAGE
        # ====================================================

        if customer_email_queued:

            flash(
                f"✅ 已成功開通「{item['name']}」。"
                "客戶付款確認及開通通知已加入發送佇列。"
            )

        else:

            flash(
                f"✅ 已成功開通「{item['name']}」。"
                "但未能安排客戶通知電郵，"
                "請檢查Gmail設定或用戶電郵驗證狀態。"
            )

        return redirect(
            "/admin/payments",
            303
        )
    # ========================================================
    # ADMINISTRATOR PRODUCT PERMISSIONS
    # ========================================================

    @app.post("/admin/user/<int:uid>/<op>")
    def admin_user_action(uid, op):

        require_admin()

        if not one(
            "SELECT id FROM users WHERE id=?",
            (uid,)
        ):

            abort(404)

        access_operations = {
            "grant": ("interview", True),
            "revoke": ("interview", False),
            "grantwritten": ("written", True),
            "revokewritten": ("written", False),
        }

        with db():

            db().execute("BEGIN IMMEDIATE")

            if op in access_operations:

                product, grant = access_operations[op]

                if grant:

                    if not paid(uid, product):

                        db().execute(
                            """
                            INSERT INTO orders(
                                ref,
                                uid,
                                amount,
                                product,
                                paid
                            )
                            VALUES (?,?,0,?,1)
                            """,
                            (
                                "admin-"
                                + secrets.token_hex(12),
                                uid,
                                product
                            )
                        )

                else:

                    db().execute(
                        """
                        UPDATE orders
                        SET paid=-1
                        WHERE uid=?
                          AND product=?
                          AND paid=1
                        """,
                        (uid, product)
                    )

            elif op == "resettrial":

                db().execute(
                    """
                    UPDATE users
                    SET trial_used=0
                    WHERE id=?
                    """,
                    (uid,)
                )

            elif op == "resetrun":

                db().execute(
                    """
                    DELETE FROM runs
                    WHERE uid=?
                    """,
                    (uid,)
                )

            else:

                abort(400, "操作不正確。")

        flash("用戶產品權限已更新。")

        return redirect(
            "/admin",
            303
        )




PRICE = PRODUCTS["interview"]["price"]

INTERVIEW_PRICE = PRODUCTS["interview"]["price"]

WRITTEN_PRICE = PRODUCTS["written"]["price"]


def paid(uid, product="interview"):

    return product_paid(
        one,
        uid,
        product
    )


def written_paid(uid):

    return paid(uid, "written")


def interview_paid(uid):

    return paid(uid, "interview")


def pending_payment(uid, product="interview"):

    return product_pending(
        one,
        uid,
        product
    )


def payment_pending(uid, product="interview"):

    return pending_payment(uid, product)


def selected_product(product):

    if product not in PRODUCTS:
        abort(404)

    return PRODUCTS[product]



# ============================================================
# IO INTERVIEW — FIXED APP
# ============================================================

# ============================================================
# IMPORTS
# ============================================================

import json
import math
import os
import random
import re
import secrets
import sqlite3
import time
import urllib.request
import urllib.error
import base64
import hashlib
import hmac
import requests
from html import escape

from concurrent.futures import ThreadPoolExecutor
from email.message import EmailMessage
from email.utils import formataddr
from email.policy import SMTP

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import AuthorizedSession
from google.auth.exceptions import RefreshError, TransportError

from email_validator import validate_email, EmailNotValidError

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import stripe

from flask import (
    Flask,
    abort,
    g,
    redirect,
    render_template_string,
    request,
    session,
    send_file,
    send_from_directory,
    url_for,
    flash,
)

from werkzeug.security import generate_password_hash, check_password_hash




# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent

DATA_DIR = Path(os.getenv("DATA_DIR", str(ROOT))).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB = Path(os.getenv("DB_PATH", str(DATA_DIR / "shop.sqlite3"))).resolve()
DB.parent.mkdir(parents=True, exist_ok=True)


# ============================================================
# STORAGE DIRECTORIES
# ============================================================

AUDIO_DIR = DATA_DIR / "audio"
PROOF_DIR = DATA_DIR / "proofs"
QR_DIR = DATA_DIR / "qr"
VIDEO_DIR = DATA_DIR / "videos"
BACKUP_DIR = DATA_DIR / "backups"
EXTRA = ROOT / "extra_questions.json"

for directory in (AUDIO_DIR, PROOF_DIR, QR_DIR, VIDEO_DIR, BACKUP_DIR):
    directory.mkdir(parents=True, exist_ok=True)


# ============================================================
# WEBSITE SETTINGS
# ============================================================

BASE = os.getenv("BASE_URL", "http://127.0.0.1:5000").strip().rstrip("/")
HK = timezone(timedelta(hours=8))



# ============================================================
# ADMINISTRATOR CONFIGURATION
# ============================================================

ADMIN_USER = os.getenv("ADMIN_USER", "admin").strip().casefold()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")


# ============================================================
# AI QUESTION GENERATION
# ============================================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()


# ============================================================
# STRIPE PAYMENT
# ============================================================

STRIPE_KEY = os.getenv("STRIPE_SECRET_KEY", "").strip()
WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "").strip()
STRIPE_ENABLED = bool(STRIPE_KEY and WEBHOOK_SECRET)

stripe.api_key = STRIPE_KEY
LIVE = STRIPE_KEY.startswith("sk_live_")

if LIVE and not BASE.startswith("https://"):
    raise RuntimeError("Live Stripe payments require HTTPS BASE_URL.")


# ============================================================
# APPLICATION SECRET
# ============================================================

APP_SECRET = os.getenv("APP_SECRET", "")

if len(APP_SECRET) < 32:
    raise RuntimeError("APP_SECRET must contain at least 32 characters.")


# ============================================================
# GOOGLE GMAIL API CONFIGURATION
# ============================================================

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
GOOGLE_REFRESH_TOKEN = os.getenv("GOOGLE_REFRESH_TOKEN", "").strip()
GMAIL_SENDER = os.getenv("GMAIL_SENDER", "").strip()


# ============================================================
# GMAIL API ENDPOINTS
# ============================================================

GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
GMAIL_TOKEN_URI = "https://oauth2.googleapis.com/token"
GMAIL_SEND_ENDPOINT = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"
GMAIL_TIMEOUT = 15
GMAIL_DISPLAY_NAME = "IO 筆試及面試練習室"


# ============================================================
# ADMIN EMAIL CONFIGURATION
# ============================================================

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip() or GMAIL_SENDER

PAYMENT_EMAIL_ENABLED = os.getenv("PAYMENT_EMAIL_ENABLED", "true").strip().lower() in (
    "true", "1", "yes", "on"
)

FPS_UPLOAD_EMAIL_ENABLED = os.getenv("FPS_UPLOAD_EMAIL_ENABLED", "true").strip().lower() in (
    "true", "1", "yes", "on"
)

PAYMENT_EMAIL_EXECUTOR = ThreadPoolExecutor(
    max_workers=2, thread_name_prefix="payment-email"
)


# ============================================================
# SUPPORT EMAIL CONFIGURATION
# ============================================================

SUPPORT_EMAIL = (
    os.getenv("SUPPORT_EMAIL", "admin@dsinterviewroom.com").strip()
    or "admin@dsinterviewroom.com"
)

try:
    SUPPORT_EMAIL = validate_email(
        SUPPORT_EMAIL, check_deliverability=False, allow_smtputf8=False
    ).normalized
    print(f"[SUPPORT EMAIL] Support contact: {SUPPORT_EMAIL}", flush=True)
except EmailNotValidError:
    print("[SUPPORT EMAIL ERROR] Invalid support email address.", flush=True)
    SUPPORT_EMAIL = "admin@dsinterviewroom.com"


# ============================================================
# ADMIN EMAIL VALIDATION
# ============================================================

if ADMIN_EMAIL:
    try:
        ADMIN_EMAIL = validate_email(
            ADMIN_EMAIL, check_deliverability=False, allow_smtputf8=False
        ).normalized
        print("[PAYMENT EMAIL] Admin email configured.", flush=True)
    except EmailNotValidError:
        print("[PAYMENT EMAIL ERROR] Invalid administrator email address.", flush=True)
        ADMIN_EMAIL = ""
else:
    print("[PAYMENT EMAIL ERROR] Administrator email not configured.", flush=True)


# ============================================================
# GMAIL CONFIGURATION VALIDATION
# ============================================================

EMAIL_CONFIG = {
    "GOOGLE_CLIENT_ID": GOOGLE_CLIENT_ID,
    "GOOGLE_CLIENT_SECRET": GOOGLE_CLIENT_SECRET,
    "GOOGLE_REFRESH_TOKEN": GOOGLE_REFRESH_TOKEN,
    "GMAIL_SENDER": GMAIL_SENDER,
}

MISSING_EMAIL_CONFIG = [name for name, value in EMAIL_CONFIG.items() if not value]
EMAIL_ENABLED = not MISSING_EMAIL_CONFIG

GMAIL_SENDER_VALID = False
if GMAIL_SENDER:
    try:
        sender_result = validate_email(
            GMAIL_SENDER, check_deliverability=False, allow_smtputf8=False
        )
        GMAIL_SENDER = sender_result.normalized
        GMAIL_SENDER_VALID = True
    except EmailNotValidError:
        GMAIL_SENDER_VALID = False
        EMAIL_ENABLED = False


# ============================================================
# EMAIL VERIFICATION SETTINGS
# ============================================================

EMAIL_CODE_EXPIRY = 600
EMAIL_CODE_COOLDOWN = 60
EMAIL_MAX_ATTEMPTS = 5
EMAIL_HOURLY_LIMIT = 5
EMAIL_GLOBAL_HOURLY_LIMIT = 100


# ============================================================
# EMAIL SERVICE STARTUP DIAGNOSTICS
# ============================================================

print("=" * 60, flush=True)
print("[SYSTEM] IO Interview application starting.", flush=True)

if EMAIL_ENABLED:
    print("[EMAIL] Gmail configuration present.", flush=True)
    print("[EMAIL] Automatic verification service enabled.", flush=True)
    print("[EMAIL] Registration verification enabled.", flush=True)
    print("[EMAIL] Password reset verification enabled.", flush=True)
    print("[EMAIL] Existing account email linking enabled.", flush=True)
    print("[EMAIL] Gmail authorization will be checked during email submission.", flush=True)
else:
    print("[EMAIL ERROR] Gmail service is disabled.", flush=True)
    if MISSING_EMAIL_CONFIG:
        print("[EMAIL ERROR] Missing environment variables: " + ", ".join(MISSING_EMAIL_CONFIG), flush=True)
    if GMAIL_SENDER and not GMAIL_SENDER_VALID:
        print("[EMAIL ERROR] GMAIL_SENDER format is invalid.", flush=True)

print(f"[EMAIL] Verification expiry: {EMAIL_CODE_EXPIRY // 60} minutes.", flush=True)
print(f"[EMAIL] Request cooldown: {EMAIL_CODE_COOLDOWN} seconds.", flush=True)
print("=" * 60, flush=True)


# ============================================================
# INTERVIEW PLAN
# ============================================================

PLAN = [
    ("intro", "自我介紹", 1, 180),
    ("personal", "個人題", 2, 120),
    ("situation", "情景題", 2, 240),
    ("news", "時事題", 1, 240),
    ("department", "部門題", 2, 180),
    ("national", "國情題", 1, 180),
]

TOTAL = sum(count * seconds for _, _, count, seconds in PLAN)
QUESTION_COUNT = sum(count for _, _, count, _ in PLAN)
SECTIONS = {key: label for key, label, _, _ in PLAN}


# ============================================================
# FLASK APPLICATION  (MUST COME BEFORE ANY @app DECORATOR)
# ============================================================

app = Flask(__name__, static_folder=None)

app.config.update(
    SECRET_KEY=APP_SECRET,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=BASE.startswith("https://"),
    MAX_CONTENT_LENGTH=105 * 1024 * 1024,
)


# ============================================================
# FILE UPLOAD LIMITS
# ============================================================

VIDEO_LIMIT = 100 * 1024 * 1024
FILE_LIMIT = 15 * 1024 * 1024


# ============================================================
# CONTEXT PROCESSOR  (after app exists)
# ============================================================

@app.context_processor
def inject_support_email():
    return {
        "support_email": SUPPORT_EMAIL,
        "current_year": datetime.now(HK).year,
        "support_hours": setting("support_hours"),
        "support_response_time": setting("support_response_time"),
    }
# ============================================================
# DATABASE
# ============================================================

import os

DB = os.environ.get("DATABASE_PATH", "app.db")


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB, timeout=30)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
        g.db.execute("PRAGMA busy_timeout=30000")
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def one(sql, args=()):
    return db().execute(sql, args).fetchone()


def all_rows(sql, args=()):
    return db().execute(sql, args).fetchall()

# ============================================================
# SETTINGS HELPERS
# ============================================================

def setting(key, default=""):
    row = one("SELECT value FROM settings WHERE key=?", (key,))
    return row["value"] if row else default


def save_setting(key, value):
    db().execute(
        """
        INSERT INTO settings(key,value) VALUES (?,?)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value
        """,
        (key, str(value)),
    )


def get_support_email():
    configured = setting("support_email", "").strip()
    if configured:
        try:
            return validate_email(
                configured, check_deliverability=False, allow_smtputf8=False
            ).normalized
        except EmailNotValidError:
            pass
    return SUPPORT_EMAIL


# ============================================================
# JSON ENCODING
# ============================================================

def encode(value):
    return json.dumps(value, ensure_ascii=False)


def parse_follow(raw):
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(x).strip() for x in parsed if str(x).strip()]
    except (ValueError, TypeError):
        pass
    return [line.strip() for line in str(raw).splitlines() if line.strip()]


# ============================================================
# PRIVACY POLICY TEMPLATE
# ============================================================

PRIVACY_TEMPLATE = """
<!doctype html>
<html lang="zh-HK">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>私隱政策 · IO 筆試及面試練習室</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
         "PingFang HK", "Microsoft JhengHei", sans-serif;
         line-height: 1.7; color:#1f2937; background:#f8fafc; margin:0; padding:0; }
  .wrap { max-width:820px; margin:0 auto; padding:40px 20px 80px; }
  .card { background:#fff; border-radius:12px; padding:32px 28px;
          box-shadow:0 2px 12px rgba(0,0,0,.06); }
  h1 { font-size:1.75rem; margin:0 0 8px; color:#0f172a; }
  .updated { color:#64748b; font-size:.9rem; margin-bottom:28px; }
  h2 { font-size:1.15rem; margin:32px 0 10px; color:#0f172a;
       border-bottom:1px solid #e2e8f0; padding-bottom:6px; }
  p, li { margin:8px 0; }
  ul { padding-left:22px; }
  a { color:#2563eb; }
  .contact-box { background:#f1f5f9; border-left:4px solid #2563eb;
                 padding:16px 18px; border-radius:6px; margin-top:12px; }
  .contact-box p { margin:4px 0; }
  .back { display:inline-block; margin-top:32px; color:#2563eb;
          text-decoration:none; }
  .back:hover { text-decoration:underline; }
</style>
</head>
<body>
<div class="wrap">
  <div class="card">
    <h1>私隱政策</h1>
    <p class="updated">最後更新：{{ updated }}</p>

    <p>本私隱政策說明「IO 筆試及面試練習室」（下稱「本網站」）如何收集、使用、儲存及保護你的個人資料。使用本網站即表示你同意本政策所述做法。</p>

    <h2>1. 我們收集的資料</h2>
    <ul>
      <li><strong>帳戶資料：</strong>姓名、電郵地址、密碼（以雜湊形式儲存）。</li>
      <li><strong>使用資料：</strong>練習紀錄、作答文字、錄音檔案、評分及評語。</li>
      <li><strong>付款資料：</strong>付款證明檔案、金額、備註。</li>
      <li><strong>技術資料：</strong>IP 地址、瀏覽器類型、存取時間。</li>
    </ul>

    <h2>2. 我們如何使用你的資料</h2>
    <ul>
      <li>提供及改善本網站的面試練習服務。</li>
      <li>處理付款、核對付款證明及開通使用權限。</li>
      <li>發送帳戶驗證碼、密碼重設連結及付款通知。</li>
      <li>回覆你的查詢及支援請求。</li>
      <li>偵測及防止欺詐、濫用或安全事件。</li>
    </ul>

    <h2>3. 資料儲存及安全</h2>
    <ul>
      <li>資料儲存於本網站伺服器上的 SQLite 資料庫。</li>
      <li>密碼以 werkzeug 雜湊儲存，我們無法讀取你的明文密碼。</li>
      <li>錄音及付款證明檔案儲存於受限制的目錄，僅授權人員可存取。</li>
      <li>我們採取合理技術及管理措施保護資料，但無法保證互聯網傳輸絕對安全。</li>
    </ul>

    <h2>4. 資料分享</h2>
    <p>我們不會出售你的個人資料。我們僅在以下情況分享資料：</p>
    <ul>
      <li>與服務供應商（例如 Stripe、Gmail API）分享，以完成付款或發送電郵。</li>
      <li>應法律要求或執法機關的合法請求。</li>
      <li>為保護本網站、用戶或公眾的權利及安全。</li>
    </ul>

    <h2>5. 你的權利</h2>
    <ul>
      <li>查閱、更正或刪除你的個人資料。</li>
      <li>撤回同意（可能影響服務提供）。</li>
      <li>要求我們說明資料使用方式。</li>
    </ul>
    <p>如需行使上述權利，請透過下方支援電郵聯絡我們。</p>

    <h2>6. 資料保留</h2>
    <ul>
      <li>帳戶資料：保留至你要求刪除帳戶為止。</li>
      <li>練習紀錄及錄音：保留至你要求刪除或帳戶終止後 12 個月。</li>
      <li>付款證明：依稅務及會計要求保留。</li>
    </ul>

    <h2>7. Cookies</h2>
    <p>本網站使用必要的 session cookie 維持登入狀態。我們不使用第三方廣告 cookie。</p>

    <h2>8. 兒童私隱</h2>
    <p>本網站不針對 16 歲以下人士。如你認為我們無意中收集了兒童資料，請聯絡我們刪除。</p>

    <h2>9. 政策更新</h2>
    <p>我們可能不時更新本政策。更新後會在本頁顯示最新日期。重大變更會透過網站公告或電郵通知。</p>

    <h2>10. 聯絡我們</h2>
    <div class="contact-box">
      {% if support_email %}
      <p><strong>支援電郵：</strong>
        <a href="mailto:{{ support_email }}">{{ support_email }}</a>
      </p>
      {% else %}
      <p><strong>支援電郵：</strong>暫未設定，請稍後再試。</p>
      {% endif %}
      {% if support_hours %}
      <p><strong>支援時間：</strong>{{ support_hours }}</p>
      {% endif %}
      {% if support_response_time %}
      <p><strong>回覆時間：</strong>{{ support_response_time }}</p>
      {% endif %}
    </div>

    <a class="back" href="/">← 返回首頁</a>
  </div>
</div>
</body>
</html>
"""


# ============================================================
# PRIVACY ROUTE
# ============================================================

@app.route("/privacy")
def privacy():
    return render_template_string(
        PRIVACY_TEMPLATE,
        support_email=get_support_email(),
        support_hours=setting("support_hours"),
        support_response_time=setting("support_response_time"),
        updated=setting("privacy_updated", "2026-01-01"),
    )


# ============================================================
# HEALTH CHECK (useful for Render)
# ============================================================

@app.route("/healthz")
def healthz():
    return "ok", 200


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

REPAIR_KEY = "migration_free_trial_repair_v2"




# ============================================================
# ENTRYPOINT
# ============================================================

# Initialize the database at import time so Gunicorn workers
# have tables ready on first request.




# ============================================================
# EMAIL SERVICE STARTUP DIAGNOSTICS
# ============================================================

print(
    "=" * 60,
    flush=True
)

print(
    "[SYSTEM] IO Interview application starting.",
    flush=True
)

if EMAIL_ENABLED:

    print(
        "[EMAIL] Gmail configuration present.",
        flush=True
    )

    print(
        "[EMAIL] Automatic verification service enabled.",
        flush=True
    )

    print(
        "[EMAIL] Registration verification enabled.",
        flush=True
    )

    print(
        "[EMAIL] Password reset verification enabled.",
        flush=True
    )

    print(
        "[EMAIL] Existing account email linking enabled.",
        flush=True
    )

    print(
        "[EMAIL] Gmail authorization will be checked "
        "during email submission.",
        flush=True
    )

else:

    print(
        "[EMAIL ERROR] Gmail service is disabled.",
        flush=True
    )

    if MISSING_EMAIL_CONFIG:

        print(
            "[EMAIL ERROR] Missing environment variables: "
            + ", ".join(MISSING_EMAIL_CONFIG),
            flush=True
        )

    if GMAIL_SENDER and not GMAIL_SENDER_VALID:

        print(
            "[EMAIL ERROR] GMAIL_SENDER format is invalid.",
            flush=True
        )

print(
    f"[EMAIL] Verification expiry: "
    f"{EMAIL_CODE_EXPIRY // 60} minutes.",
    flush=True
)

print(
    f"[EMAIL] Request cooldown: "
    f"{EMAIL_CODE_COOLDOWN} seconds.",
    flush=True
)

print(
    "=" * 60,
    flush=True
)


# ============================================================
# INTERVIEW PLAN
# ============================================================

PLAN = [

    (
        "intro",
        "自我介紹",
        1,
        180
    ),

    (
        "personal",
        "個人題",
        2,
        120
    ),

    (
        "situation",
        "情景題",
        2,
        240
    ),

    (
        "news",
        "時事題",
        1,
        240
    ),

    (
        "department",
        "部門題",
        2,
        180
    ),

    (
        "national",
        "國情題",
        1,
        180
    ),

]


# ============================================================
# INTERVIEW TOTAL TIME
# ============================================================

TOTAL = sum(

    count * seconds

    for _, _, count, seconds in PLAN

)


# ============================================================
# TOTAL NUMBER OF QUESTIONS
# ============================================================

QUESTION_COUNT = sum(

    count

    for _, _, count, _ in PLAN

)


# ============================================================
# INTERVIEW SECTION NAMES
# ============================================================

SECTIONS = {

    key: label

    for key, label, _, _ in PLAN

}

# ============================================================
# DATABASE
# ============================================================



# ============================================================
# CLOSE DATABASE CONNECTION
# ============================================================



# ============================================================
# FETCH ONE DATABASE RECORD
# ============================================================



# ============================================================
# FETCH MULTIPLE DATABASE RECORDS
# ============================================================



# ============================================================
# GET WEBSITE SETTINGS
# ============================================================



# ============================================================
# SAVE WEBSITE SETTINGS
# ============================================================



# ============================================================
# JSON ENCODING
# ============================================================



# ============================================================
# PARSE FOLLOW-UP QUESTIONS
# ============================================================



# bank.py
# ============================================================
# IMMIGRATION OFFICER INTERVIEW QUESTION BANK
# Rewritten: detailed model answers + expanded question set
# ============================================================

def q(section, question, answer, follow=None, framework="",
      published="", source=""):
    """Create one question card. Keeps the bank readable and extensible."""
    return {
        "section": section,
        "question": question,
        "answer": answer.strip(),
        "follow": follow or [],
        "framework": framework.strip(),
        "published": published,
        "source": source,
    }


BANK = [

    # ========================================================
    # SECTION 1: INTRO
    # ========================================================

    q("intro",
      "用廣東話介紹自己。揀一段經歷，講清楚點解你想做入境事務主任。",
      """
長官，我叫［姓名］，現時［工作／讀書背景］。過去幾年，我累積咗一啲同「核實資料、向人解釋決定」相關嘅經驗，令我確立投考入境事務主任嘅志願。

長官，我記得有一次［具體困難，例如：喺客戶服務工作中，發現一份申請資料前後矛盾］，當時我負責［你嘅責任，例如：核對申請人身份同文件］。我先［核實嘅步驟，例如：逐項對照文件正本、查閱系統紀錄、向申請人確認關鍵事實］，再［採取嘅行動，例如：清楚向申請人解釋差異、請佢提供補充證明、並將個案轉介相關組別跟進］，結果［真實結果，例如：申請人補交文件後順利完成申請，亦表示明白程序］。

長官，呢次經歷令我發現，我唔單止享受查根究底嘅過程，更享受喺壓力下用清楚嘅語言向對方解釋判斷嘅依據。我認為入境事務主任正正係一份「既要核實、又要解釋、亦要帶隊」嘅工作——由口岸查驗、簽證審批到調查行動，每一環都要求同事既專業又同理心。我希望將呢個長處帶入部門，並喺實際工作同持續培訓中，學習成為一位可以帶領團隊、同時守住程序同原則嘅主任。
      """,
      ["如果只得最後三十秒，你最想考官記得邊一點？",
       "呢段經歷入面，邊部分係你獨立決定？",
       "如果再有一次，你會點樣做得更好？"],
      """
【四段式：背景 → 事件 → 發現 → 動機】
1. 背景：姓名、現況（一句）
2. 事件：一次具體困難，你負責咩，採取咗咩行動，結果點
3. 發現：呢次經歷令你發現自己邊項特質適合呢份工
4. 動機：連繫入境處嘅角色（核實 / 解釋 / 帶隊）
提示：唔好只講「我鍾意幫人」，要講你點樣「核實」同「解釋」。
      """),

    q("intro",
      "Introduce yourself in English. Tell us about a decision you took responsibility for.",
      """
Sir/Madam, my name is [name]. In my [role], I was responsible for [task]. When [problem] arose, I first checked [fact], then decided to [action], and the outcome was [outcome].

Sir/Madam, what made that decision meaningful to me was not only the result, but the fact that I had to weigh speed against accuracy. I documented my reasoning, informed the relevant stakeholders, and accepted responsibility for the outcome. I also reviewed afterwards whether a different approach would have been better, and I noted that for future reference.

Sir/Madam, that experience is one reason I want to join the Immigration Department: the role combines factual judgment with public service. An Immigration Officer must verify facts carefully, explain decisions clearly, and lead a team under pressure. I believe the habits I developed in that decision — checking, documenting, and taking ownership — are directly relevant to that work.
      """,
      ["What part of that decision was yours rather than the team's?",
       "What would you have done if your first choice had failed?",
       "How did you know your decision was the right one?"],
      """
【四段式：Who → What → Why it matters → Why ImmD】
1. Name + role
2. One decision: checked X → decided Y → outcome Z
3. Reflection: weigh speed vs accuracy; documented reasoning
4. Connect to the role: factual judgment + public service + team leadership
      """),

    q("intro",
      "請用普通話介紹自己，重點說明一次你協助別人解決問題的經歷。",
      """
長官，我叫［姓名］，目前［工作／讀書背景］。我想分享一次協助別人解決問題的經歷。

長官，當時有一位［服務對象，例如：長者］遇到［具體問題，例如：唔清楚點樣補交申請文件］。我先確認［關鍵事實，例如：佢手上已有邊啲文件、欠邊啲文件、截止日期係幾時］，再以［行動，例如：用簡單步驟寫低要補交嘅文件、幫佢預約、提醒佢帶正本］協助佢，最後［結果，例如：佢喺截止前順利補交，亦表示明白下一步］。

長官，呢次經歷讓我明白，要令對方真正明白，唔單止要「做對程序」，仲要「講清楚下一步」。我認為入境處每日面對大量查詢同申請，同事既要按程序辦事，又要用對方聽得明嘅語言解釋。呢種「程序 + 溝通」嘅結合，正正係我希望喺入境事務主任崗位發揮嘅地方。
      """,
      ["如果對方不同意你的建議，你會怎樣回應？",
       "你點知道對方真係明白你嘅解釋？",
       "呢次經歷對你日後服務市民有咩啟發？"],
      """
【四段式：背景 → 事件 → 發現 → 連繫工作】
1. 姓名 + 現況
2. 服務對象、問題、行動、結果
3. 「程序對」同「講得明」同樣重要
4. 連繫入境處：每日處理查詢同申請
      """),

    q("intro",
      "點解你選擇投考入境事務主任，而唔係其他紀律部隊？",
      """
長官，我喺投考前認真了解過幾個紀律部隊嘅工作重點。警務處側重治安同刑事調查，消防處側重滅火救援，懲教署側重在囚人士管理。最後選擇入境事務處，係因為佢嘅工作範圍同市民接觸面最廣，而且「服務 + 執法 + 國際聯繫」嘅組合喺其他紀律部隊相對少見。

長官，據我理解，入境處嘅工作既包括口岸出入境查驗，亦涵蓋簽證審批、身份證同特區護照簽發、出生登記，以至調查非法勞工、處理免遣返聲請等執法工作。換句話說，一個香港市民由出生到離世，幾乎每個階段都會接觸到入境處；而一名旅客由抵港到離境，亦離不開入境處嘅查驗。

長官，我過去嘅［具體經驗，例如：喺銀行做客戶服務時處理過身份核實同解釋政策］令我發現自己喜歡喺前線同時處理「核實資料」同「向人解釋決定」嘅工作。我認為入境處最能發揮呢個長處，同時讓我喺紀律部隊嘅框架下持續成長。
      """,
      ["你對入境處邊一項工作最有興趣？點解？",
       "如果獲派去一個你唔熟悉嘅崗位，你會點準備？",
       "你對「紀律」同「服務」嘅平衡有咩睇法？"],
      """
【四段式：比較 → 事實 → 個人經驗 → 結論】
1. 比較過邊幾個部隊（唔好貶低其他部隊）
2. 入境處工作範圍廣（出生到離世 / 旅客抵港到離境）
3. 個人經驗：核實 + 解釋
4. 結論：入境處最能發揮
      """),

    q("intro",
      "你覺得自己最大嘅優點同缺點係咩？請各舉一個例子。",
      """
長官，我最大嘅優點係「核對習慣」——我做任何資料處理都會核對兩次。例如［具體例子，例如：喺處理客戶申請時，我會先對照系統紀錄同文件正本，再請同事做第二重覆核］，呢個習慣令我過去［具體成果，例如：從未試過因資料錯誤而要重新處理個案］。

長官，我嘅缺點係以前唔太敢打斷人，導致有時喺會議上錯過確認重點嘅機會。後來我學會用禮貌方式講：「唔好意思，我想確認一下你意思係咪……」，結果溝通反而更順暢。我明白呢個缺點唔會一夜消失，但我會持續提醒自己：確認重點係負責任嘅表現，唔係打斷人。
      """,
      ["你嘅缺點喺壓力下會唔會更明顯？",
       "同事會點形容你？",
       "你最近一次收到嘅批評係咩？"],
      """
【四段式：優點 + 例子 → 缺點 + 例子 → 反思 → 承諾】
1. 優點：同工作相關，有具體成果
2. 缺點：真實但唔致命
3. 反思：缺點唔需要掩飾
4. 承諾：會繼續提醒自己
      """),

    q("intro",
      "你點樣理解入境事務主任嘅角色？",
      """
長官，我理解入境事務主任嘅角色係「三重身份」：政策執行者、前線領導者、部門代表。

長官，作為政策執行者，主任要確保出入境政策同程序喺前線準確落實，包括核實資料、按程序審批、同記錄決定依據；作為前線領導者，主任要帶領團隊、分配工作、處理突發事件，並喺壓力下保持團隊士氣；作為部門代表，主任要喺市民同旅客面前清晰解釋決定，維護部門嘅專業形象。

長官，我認為三者缺一不可：只有執行而冇領導，團隊會失去方向；只有領導而冇解釋，市民會失去信任。呢個正正係我希望喺入境事務主任崗位學習同實踐嘅地方。
      """,
      ["你覺得最難處理嘅係邊一方面？",
       "如果你嘅決定被市民質疑，你會點解釋？",
       "你覺得主任最需要嘅領導特質係咩？"],
      """
【三層角色框架】
1. 政策執行者（核實 / 審批 / 記錄）
2. 前線領導者（帶隊 / 分配 / 應變）
3. 部門代表（解釋 / 專業形象）
結尾：三者缺一不可
      """),

    q("intro",
      "過去一年，你為投考呢個職位做過咩準備？",
      """
長官，過去一年我從三方面準備：知識、技能、心態。

長官，知識方面，我閱讀咗入境處年報、新聞公報同施政報告，並持續留意部門近期動態，例如 Skytrax 2025 獲獎、皇崗口岸合作查驗、「Go香港」應用程式同人才入境計劃。我亦整理咗一份筆記，將部門架構、主要服務同近期政策分類，方便自己覆習。

技能方面，我練習咗用廣東話、英文同普通話介紹自己，並請朋友做模擬面試，針對情境題練習「先穩定、再處理、後記錄」嘅作答結構。

心態方面，我提醒自己唔好只背答案，而要理解政策背後嘅原因，例如點解要有風險為本嘅出入境管理、點解電子簽證要兼顧長者需要。我認為呢種理解，比死記硬背更能應付面試同日後工作。
      """,
      ["你覺得自己仲有邊方面未準備好？",
       "你點樣確定自己適合呢份工？",
       "如果今次唔成功，你下一步會點？"],
      """
【三方面框架】
1. 知識：年報、新聞、施政報告、部門動態
2. 技能：語言、模擬面試、作答結構
3. 心態：明白政策背後原因
      """),

    q("intro",
      "你點樣喺壓力下保持表現？舉一個真實例子。",
      """
長官，我認為壓力下保持表現嘅關鍵係「先穩定自己，再處理問題」。

長官，我記得有一次［具體壓力情境，例如：活動前一日供應商臨時取消］，當時我提醒自己先深呼吸，並列出最需要處理嘅三項：第一，確認有冇替代方案；第二，通知相關人；第三，準備最壞情況嘅應變。我再逐項完成，結果［真實結果，例如：活動順利舉行，上司亦讚我應變快］。

長官，事後我檢視咗自己嘅處理方式，發現「列出三項」幫我避免咗慌亂，但「通知相關人」可以做得更早。呢個檢視習慣，我認為對入境處前線工作好重要，因為突發事件往往需要即時判斷同事後檢討。
      """,
      ["如果壓力持續幾個星期，你會點處理？",
       "你有冇試過壓力影響表現？後來點改善？",
       "你會點支援一位壓力好大嘅同事？"],
      """
【四段式：壓力來源 → 即時反應 → 方法 → 反思】
1. 壓力來源要具體
2. 先穩定再處理
3. 分優先、求助、事後檢視
4. 連繫入境處工作
      """),

    q("intro",
      "你覺得自己嘅溝通能力適合做前線工作嗎？舉例說明。",
      """
長官，我認為自己嘅溝通能力適合做前線工作，因為我習慣「先確認對方需要，再解釋下一步」。

長官，我記得有一次［具體例子，例如：一位長者唔明白點樣補交文件］，我先問佢「你最擔心邊一部分？」，了解佢嘅需要，再用簡單詞語同具體例子解釋，並請對方用自己嘅說話講返一次，確保佢明白。結果［真實結果，例如：佢順利補交，亦冇再重複問同一問題］。

長官，我明白前線溝通唔止係「講清楚」，仲要「聽得明」同「處理情緒」。如果對方情緒激動，我會先簡短承認感受，再解釋程序同下一步。呢種「確認需要 → 清楚解釋 → 確認理解」嘅習慣，我認為正正適合入境處櫃位同口岸嘅前線工作。
      """,
      ["如果對方情緒激動，你會點調整？",
       "你點確認對方真係明白？",
       "你有冇試過解釋完之後對方仍然誤解？點補救？"],
      """
【四段式：立場 → 例子 → 方法 → 反思】
1. 立場：適合，習慣先確認需要
2. 例子：具體溝通經歷 + 結果
3. 方法：確認理解、情緒處理、傳譯
4. 反思：講清楚 + 聽得明
      """),

    q("intro",
      "你對「服務市民」同「執行政策」之間嘅張力有咩睇法？",
      """
長官，我認為「服務市民」同「執行政策」唔一定對立，關鍵係「透明同一致」。

長官，政策背後通常有公共利益考慮。前線同事如果清楚解釋政策原因，市民即使唔完全同意，亦較容易接受。例如［具體例子，例如：簽證申請要求補充文件］，如果同事只講「規定係咁」，市民會覺得冷漠；但如果解釋「呢份文件係用嚟核實［具體目的］，保障申請人同公眾」，市民會較理解。

長官，我認為平衡點係：程序一致（對所有人用同一標準）、解釋清楚（用對方聽得明嘅語言）、態度尊重（承認對方感受）。呢三點正正係入境處前線同事每日都要實踐嘅。
      """,
      ["如果市民嘅情況好特殊，你會點做？",
       "你會點向上司反映政策上嘅困難？",
       "你覺得前線同事最需要咩支援？"],
      """
【三層框架】
1. 立場：唔一定對立
2. 分析：政策有公共利益 + 具體例子
3. 平衡：程序一致 + 解釋清楚 + 態度尊重
      """),

    q("intro",
      "你點樣理解「政治中立」？紀律部隊人員可以表達政治立場嗎？",
      """
長官，我理解「政治中立」係指公務員喺執行職務時，必須不偏不倚、按程序辦事，唔會因為個人政治立場而影響決定或對待市民嘅方式。

長官，我認為紀律部隊人員喺私人時間可以持有個人政治觀點，但必須注意三點：第一，唔可以喺執行職務時表達或流露政治立場；第二，唔可以參與可能令人質疑其公正性嘅政治活動；第三，喺社交媒體亦要謹慎，避免令人誤以為代表部門立場。

長官，入境處每日面對來自不同背景嘅市民同旅客，政治中立係維持公眾信任嘅基礎。如果我獲聘，我會時刻提醒自己：制服代表部門，唔代表我個人。
      """,
      ["如果同事喺休息室發表強烈政治言論，你會點處理？",
       "你覺得社交媒體對紀律部隊人員嘅政治中立有咩挑戰？",
       "如果市民向你表達強烈政治不滿，你會點回應？"],
      """
【三層框架】
1. 定義：不偏不倚、按程序
2. 私人 vs 職務：三點注意
3. 入境處實際意義：制服代表部門
      """),

    q("intro",
      "你點樣理解「問責」？如果一個決定係上司指示，但最後出錯，責任誰屬？",
      """
長官，我理解「問責」包含三層：第一，對結果負責；第二，對過程負責；第三，對改善負責。

長官，如果決定係上司指示但最後出錯，我認為責任唔係單一歸屬。作為執行者，我有責任喺執行前確認自己理解正確、喺執行中記錄異常、喺發現問題時及時上報。如果我最終按指示執行但出錯，我會承擔執行層面嘅責任，同時協助調查同改善；上司則承擔決策層面嘅責任。問責嘅目的唔係搵替罪羊，而係確保同類錯誤唔會再發生。

長官，入境處工作涉及大量個人資料同執法決定，清晰嘅問責文化對維持公眾信心至關重要。
      """,
      ["如果你認為上司指示明顯有問題，你會點做？",
       "你點區分「服從」同「盲從」？",
       "你覺得部門可以點建立更好嘅問責文化？"],
      """
【三層問責 + 情境分析】
1. 結果 / 過程 / 改善
2. 執行者 vs 決策者
3. 目的：防止再犯
      """),

    q("intro",
      "你點樣理解「團隊精神」？如果團隊入面有人搭便車，你會點做？",
      """
長官，我理解「團隊精神」唔係一團和氣，而係：共同目標、清晰分工、互相補位、對結果共同承擔。

長官，如果團隊入面有人搭便車，我會分三步處理。第一，先了解原因——佢係唔清楚自己職責、能力不足、定係態度問題？第二，如果係前者，我會主動協助或重新分工；如果係態度問題，我會私下同佢講清楚我觀察到嘅情況同對團隊嘅影響，並提出具體期望。第三，如果情況持續，我會向上司反映，因為團隊精神唔應該成為縱容不負責任行為嘅借口。

長官，入境處前線工作講求互相補位，但補位唔等於長期代做。清晰嘅分工同坦誠嘅溝通，先可以維持團隊嘅長期效率。
      """,
      ["如果你私下提醒後對方反過來怪你，你會點？",
       "你點平衡「唔想搞大件事」同「唔想縱容」？",
       "你覺得上司可以點處理搭便車問題？"],
      """
【四層框架】
1. 定義：共同目標 / 清晰分工 / 互相補位 / 共同承擔
2. 三步處理：了解 → 私下溝通 → 上報
3. 界線：補位 ≠ 長期代做
4. 入境處應用
      """),

    q("intro",
      "你點樣理解「終身學習」？你最近學咗啲咩同工作相關嘅新知識？",
      """
長官，我理解「終身學習」唔係不斷報讀課程，而係保持三個習慣：第一，對新資訊保持好奇；第二，定期檢視自己嘅知識盲點；第三，將學到嘅嘢應用同分享。

長官，我最近學咗［具體例子，例如：關於香港國安法對出入境管制嘅影響、或者電子簽證系統嘅操作流程］。我嘅學習方法係：先閱讀官方文件同新聞公報，再整理重點筆記，然後同朋友或同事討論，確保自己真正理解而唔係死記。

長官，入境處面對嘅政策同科技不斷更新，例如電子簽證、e-道、人才計劃等，前線同事必須持續學習先可以準確執行政策同向市民解釋。我認為終身學習係入境事務主任嘅基本要求。
      """,
      ["你點知道自己真正理解一樣新知識？",
       "如果工作忙碌，你點擠時間學習？",
       "你會點同同事分享所學？"],
      """
【三習慣 + 例子 + 連繫】
1. 好奇 / 檢視 / 應用
2. 具體學習經歷：讀文件 → 筆記 → 討論
3. 入境處政策更新
      """),

    q("intro",
      "你點樣理解「同理心」同「專業判斷」之間嘅平衡？",
      """
長官，我理解「同理心」係理解對方嘅處境同感受；「專業判斷」係按程序同事實作出決定。兩者唔係對立，而係相輔相成——同理心幫助我哋更有效咁溝通同解釋，專業判斷確保決定公平一致。

長官，我記得有一次［具體例子，例如：一位市民因文件不齊而情緒激動］。我先用同理心回應：「我明白你好急，換轉係我都會擔心。」然後我用專業判斷解釋：「但係按程序，我哋需要［具體文件］先可以處理，我可以幫你睇下有冇其他可行方法。」結果對方情緒緩和，亦願意配合。

長官，我認為關鍵係：同理心唔等於妥協原則，專業判斷亦唔等於冷漠。入境處前線同事每日都要喺兩者之間拿捏，呢個正正係我認為呢份工作最有挑戰性亦最有滿足感嘅地方。
      """,
      ["如果對方嘅要求明顯違反程序，你點樣用同理心拒絕？",
       "你覺得同理心會唔會影響判斷客觀性？",
       "你點樣喺壓力下保持同理心？"],
      """
【三層框架】
1. 定義：同理心 + 專業判斷
2. 例子：先同理、後解釋程序
3. 關鍵：唔對立；唔等於妥協或冷漠
      """),

    # ========================================================
    # SECTION 2: PERSONAL
    # ========================================================

    q("personal",
      "講一次你收到唔容易接受、但最後幫到你嘅意見。",
      """
長官，我記得有一次喺［機構／學校］做［項目／活動］，我負責［具體職責］。當時我嘅上司／組員指出我［具體行為，例如：太急於推進、冇充分諮詢其他人］，語氣相當直接，我當下覺得委屈，因為我認為自己係為咗效率先咁做。

長官，事後我冷靜落嚟，問自己：「如果對方講嘅有一半係真，我可以點改？」我發現自己確實忽略咗團隊嘅準備時間，導致有組員跟不上進度。我嘗試［具體改法，例如：每次決定前先問三位組員意見、設定緩衝時間］，並喺下一次［具體情況，例如：另一個項目］中觀察效果。

長官，結果嗰次項目比之前順暢，組員亦主動提出更多建議。呢件事令我明白，意見唔易接受，通常正正因為佢觸及我嘅盲點；用行動證明改變，比當面辯論更有說服力。呢種「先聽、再查、後改」嘅態度，我認為正正適合入境事務主任喺前線面對同事同市民嘅工作需要。
      """,
      ["你點知道自己真係有進步？",
       "如果對方語氣唔好，你仲會唔會接受？",
       "你最近一次主動尋求意見係幾時？"],
      """
【四段式：情境 → 反應 → 改法 → 反思】
1. 情境：邊個、幾時、指出咩
2. 反應：你當時唔接受 + 內心理由
3. 改法：你試咗咩、效果如何
4. 反思：意見唔易接受，用行動證明
      """),

    q("personal",
      "如果輪班影響你原有嘅生活安排，你有咩實際準備？",
      """
長官，我明白輪班係紀律部隊工作嘅一部分，我唔會話「完全冇問題」，但我已經做咗具體準備。

長官，我預計最大挑戰係［實際限制，例如：照顧家人嘅時間］。我已經［做過嘅準備，例如：同家人講清楚輪班可能性、預先安排分擔照顧工作、調整作息時間］。如果臨時有變，我會［可行安排，例如：同同事協調換班、預留後備方案］。

長官，我明白準備唔等於一定冇問題，所以我會保持彈性，並喺真正遇到困難時及早同上司溝通，而唔係等到影響工作先講。
      """,
      ["有邊一項安排你仲未落實？",
       "你嘅家人對輪班有咩睇法？",
       "如果連續幾晚夜班，你會點保持狀態？"],
      """
【四段式：承認挑戰 → 具體準備 → 應變 → 誠實】
1. 唔會話「完全冇問題」
2. 列出已做嘅具體安排
3. 如果臨時有變
4. 未試過就如實講，保持彈性
      """),

    q("personal",
      "講一次你要帶領比自己更有經驗嘅隊員完成工作嘅經歷。",
      """
長官，我記得有一次［具體情境，例如：喺活動統籌中，我要帶領幾位比我更有經驗嘅隊員完成［任務］］。

長官，我嘅做法係：第一，先聽隊員意見，了解佢哋嘅經驗同顧慮；第二，清楚講明我負責嘅結果同時間表；第三，喺關鍵決定上，我會問「如果咁做，最壞情況係咩？」再作判斷。結果［具體結果，例如：任務按時完成，隊員亦表示分工清晰］。

長官，事後我反思，領導唔係「識最多」，而係「整合資訊 + 承擔結果」。我尊重隊員嘅經驗，但同時清楚自己嘅責任。呢種態度，我認為對入境事務主任帶領團隊好重要。
      """,
      ["如果隊友當時反對，你會改變邊一步？",
       "你點建立隊員對你嘅信任？",
       "如果隊員表現未如理想，你會點處理？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 任務、隊員背景、你嘅責任
2. 先聽 → 講明責任 → 問最壞情況
3. 結果要具體
4. 領導 = 整合資訊 + 承擔結果
      """),

    q("personal",
      "有冇一次你發現自己交咗有錯嘅資料？你第一時間做咗咩？",
      """
長官，我記得有一次我提交咗一份［文件／資料］，後來發現［具體錯誤，例如：金額填錯］。我第一時間做嘅事，係核實錯處範圍，再通知所有受影響嘅人。

長官，我嘅步驟係：停止使用 → 通知 → 提出修正 → 加設覆核。結果［具體結果，例如：受影響同事及時更正，冇造成進一步錯誤］。

長官，呢件事令我明白，錯誤不可怕，隱瞞才可怕。入境處處理大量個人資料同申請決定，一個小錯誤可能影響市民嘅申請進度，甚至部門聲譽。所以我認為「及早承認、立即修正、加設預防」係前線同事必須具備嘅習慣。
      """,
      ["如果冇人發現個錯，你仲會唔會主動講？點解？",
       "你點確保同類錯誤唔會再發生？",
       "如果錯誤影響到市民，你會點補救？"],
      """
【四段式：錯誤 → 步驟 → 反思 → 連繫工作】
1. 咩錯、幾時發現
2. 停止 → 通知 → 修正 → 防重犯
3. 錯誤不可怕，隱瞞才可怕
4. 入境處處理大量個人資料
      """),

    q("personal",
      "講一次你同同事有分歧，最後點解決。",
      """
長官，我記得有一次［具體情境］，我同一位同事喺［分歧內容，例如：活動流程安排］上有唔同意見。

長官，我嘅做法係：先聽對方完整講一次，唔打斷；重複對方論點，確認理解；提出「我哋共同目標係咩？」將討論由立場拉回目標；如果仍然有分歧，就請示上司。結果［具體結果，例如：我哋採用咗混合方案，活動順利完成］。

長官，事後我反思，分歧唔可怕，最怕係將「對事」變成「對人」。我會提醒自己：討論時針對方案，唔針對人；決定後共同執行，唔再翻舊帳。
      """,
      ["如果最後用咗對方方案但失敗，你會點？",
       "你點確保分歧唔影響工作氣氛？",
       "你有冇試過要向上司尋求裁決？"],
      """
【四段式：分歧 → 做法 → 結果 → 反思】
1. 內容、雙方立場
2. 先聽 → 重複確認 → 拉回目標 → 請示
3. 結果要具體
4. 對事不對人
      """),

    q("personal",
      "你點樣安排優先次序？舉一個工作或學業例子。",
      """
長官，我嘅優先次序原則係「先分辨緊急同重要，再考慮影響範圍」。

長官，我記得有一次［具體情境，例如：同時要準備報告、回覆客戶、處理同事請假嘅工作］，我先列出每項任務嘅截止時間同影響範圍，再同相關人確認邊項可以延後。結果［具體結果，例如：所有任務按時完成，客戶亦冇投訴］。

長官，我明白優先次序唔係一次過決定，而係要不斷更新。如果情況有變，我會重新評估，並及早同上司同相關人交代。呢種「分優先 + 保持更新」嘅習慣，我認為對入境處前線工作好重要。
      """,
      ["如果所有事都緊急，你會點揀？",
       "你有冇試過估錯優先次序？後來點修正？",
       "你點同上司交代進度？"],
      """
【四段式：原則 → 例子 → 方法 → 反思】
1. 緊急 vs 重要 + 影響範圍
2. 多項任務並行
3. 請示、交代進度、保持更新
4. 連繫前線工作
      """),

    q("personal",
      "講一次你主動做咗超出職責範圍嘅事。",
      """
長官，我記得有一次［具體情境］，我見到［具體問題，例如：一位新同事唔識用某個系統］，雖然唔係我嘅職責，但我決定主動處理。

長官，我嘅做法係：確認權限 → 通知相關人 → 完成後報告。結果［具體結果，例如：新同事順利完成工作，上司亦知道我幫咗手］。

長官，我明白主動同越權之間嘅界線係「透明」：做之前確認自己有冇權限，做之中通知相關人，做之後報告。如果上司唔認同，我會虛心聽取，因為主動唔等於可以繞過程序。
      """,
      ["如果上司唔認同你咁做，你會點？",
       "你點拿捏主動同越權之間嘅界線？",
       "呢件事之後，你有冇改變做法？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 問題、唔係你職責
2. 確認權限 → 通知 → 完成後報告
3. 結果要具體
4. 主動同越權嘅界線係「透明」
      """),

    q("personal",
      "你最近學咗咩新技能？點樣學？",
      """
長官，我最近學咗［具體技能，例如：數據整理／簡報技巧］。我嘅學習方法係「目標 + 練習 + 反饋」。

長官，我先設定具體目標，然後每日練習，再請［對象］給我反饋。過程中我遇到［具體困難］，我嘅克服方法係［具體方法］。結果［具體成果］。

長官，我認為持續學習唔止係學技能，仲係學「點樣學」。呢種適應力，我認為對入境處面對政策同科技更新好重要。
      """,
      ["你點衡量自己學到幾多？",
       "你會唔會教返同事？",
       "如果學習資源有限，你會點做？"],
      """
【四段式：技能 → 方法 → 困難 → 反思】
1. 具體講學咗咩
2. 目標 + 練習 + 反饋
3. 你遇到咩、點克服
4. 持續學習 = 適應力
      """),

    q("personal",
      "講一次你喺團隊入面擔當協調角色嘅經歷。",
      """
長官，我記得有一次［具體情境］，團隊成員背景差異好大，我擔當協調角色。

長官，我嘅做法係：了解每位成員嘅強項同限制；清楚分工；定期跟進。結果［具體結果，例如：團隊按時完成任務，成員亦表示溝通順暢］。

長官，我明白協調唔係「平均分配」，而係「令每位成員覺得有貢獻」。如果有成員唔合作，我會先了解原因，再按需要調整分工或請示上司。
      """,
      ["如果團隊成員唔合作，你會點？",
       "你點確保所有人都有貢獻？",
       "你學到咩關於團隊協作嘅事？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 成員背景、團隊目標
2. 了解強項 → 清楚分工 → 定期跟進
3. 結果要具體
4. 協調 = 令每位成員覺得有貢獻
      """),

    q("personal",
      "你點處理失敗？舉一個例子。",
      """
長官，我記得有一次［具體失敗］，事後我冷靜分析，發現失敗原因包括［原因一］同［原因二］。

長官，我嘅處理步驟係：承認失敗 → 分析原因 → 提出改善 → 付諸行動。結果［具體結果，例如：下次同類工作順利完成］。

長官，我明白失敗唔可怕，唔知點解失敗才可怕。所以我會逼自己寫低原因同改善方法，避免重複犯錯。
      """,
      ["你點面對其他人嘅失望？",
       "如果失敗係因為外力，你會點？",
       "你有冇試過同一件事失敗兩次？"],
      """
【四段式：失敗 → 分析 → 處理 → 反思】
1. 具體講咩事
2. 原因（自己 vs 外力）
3. 承認 → 分析 → 改善 → 行動
4. 失敗不可怕，唔知點解失敗才可怕
      """),

    q("personal",
      "講一次你要喺短時間內學識新工作流程嘅經歷。",
      """
長官，我記得有一次［具體情境］，我要喺［時間］內掌握一套新流程。

長官，我嘅做法係：先分辨關鍵步驟；主動向［對象］請教；自己試做；寫下筆記。結果［具體結果，例如：我喺截止前掌握流程，並可以獨立處理］。

長官，我明白快速學習嘅關鍵係「主次 + 請教 + 反饋」。如果流程中途改變，我會重新確認關鍵步驟，並及早同上司交代。
      """,
      ["你點知道自己真係掌握咗？",
       "如果流程中途改變，你會點應對？",
       "你會點記錄所學，方便日後參考？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 時間壓力、新流程
2. 分主次 → 請教 → 示範 → 試做 → 筆記
3. 結果要具體
4. 快速學習 = 主次 + 請教 + 反饋
      """),

    q("personal",
      "你點樣面對沉悶或重複嘅工作？",
      """
長官，我唔會話自己「完全唔覺得悶」，但我會用三個方法保持專注同質素。

長官，第一，設定小目標；第二，定期檢查準確度；第三，提醒自己重複工作嘅價值在於「穩定」。結果［具體例子，例如：我喺重複核對資料時保持零錯誤］。

長官，我明白重複工作嘅價值唔係「做得多」，而係「做得穩」。入境處好多程序都要求準確同一致，重複工作正正係維持服務質素嘅基礎。
      """,
      ["如果重複工作出錯，你會點處理？",
       "你覺得重複工作有咩價值？",
       "你會點鼓勵同事保持士氣？"],
      """
【三段式：承認 → 方法 → 價值】
1. 唔會話完全唔悶
2. 小目標、檢查準確度
3. 重複工作 = 穩定
      """),

    q("personal",
      "講一次你要向唔熟悉嘅人解釋複雜資訊嘅經歷。",
      """
長官，我記得有一次［具體情境］，我需要向一位［對象，例如：長者］解釋［複雜資訊，例如：申請程序］。

長官，我嘅做法係：了解對方想知咩；避免術語；請對方講返一次；提供書面摘要。結果［具體結果，例如：對方明白程序，並能自行完成下一步］。

長官，我明白解釋複雜資訊嘅關鍵係「以對方為中心」：唔係講我有幾專業，而係講對方需要知咩、點樣記得住。
      """,
      ["如果對方唔明白，你會點再解釋？",
       "你點避免用太多術語？",
       "你會唔會用例子？點揀例子？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 對象、複雜資訊、背景差異
2. 了解需要 → 避免術語 → 確認理解
3. 結果要具體
4. 以對方為中心
      """),

    q("personal",
      "你點平衡工作同個人生活？",
      """
長官，我唔會話自己「平衡得完美」，但我有具體安排。

長官，我嘅做法係：固定作息；預留運動或家人時間；同家人溝通工作安排；工作增加時調整優先次序。結果［具體例子］。

長官，我明白平衡唔係「準時收工」，而係「知道幾時要休息、幾時要支援」。如果工作突然增加，我會及早同上司溝通，並喺團隊入面互相補位。
      """,
      ["如果工作突然增加，你會點調整？",
       "你點知道自己需要休息？",
       "你會點支援一位工作過勞嘅同事？"],
      """
【四段式：承認 → 安排 → 應變 → 支援】
1. 唔會話平衡得完美
2. 作息、運動、家人
3. 工作增加時點調整
4. 留意同事狀態
      """),

    q("personal",
      "講一次你發現同事做錯事，你點處理。",
      """
長官，我記得有一次［具體情境］，我發現一位同事［具體錯誤］。

長官，我嘅做法係：私下核實事實；私下溝通；輕微就提醒，嚴重就上報。結果［具體結果］。

長官，我明白處理同事錯誤嘅關鍵係「對事不對人」：先核實，唔好未查清楚就指控；私下溝通，俾對方機會更正；嚴重或重複就上報，因為部門聲譽同公眾信任比私人關係重要。
      """,
      ["如果同事否認，你會點？",
       "你點避免令同事覺得被針對？",
       "如果錯誤影響市民，你會點補救？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 發現咩錯誤
2. 核實 → 私下溝通 → 輕微提醒 / 嚴重上報
3. 結果要具體
4. 對事不對人
      """),

    q("personal",
      "你點理解「誠信」？舉例說明你點實踐。",
      """
長官，我理解「誠信」係指「唔隱瞞、唔濫用、一致」。

長官，唔隱瞞即係犯錯要主動講；唔濫用即係唔利用職權；一致即係對所有人用同一標準。我記得有一次［具體例子］，我選擇主動承認錯誤，雖然唔容易，但結果［具體結果］。

長官，我認為誠信係紀律部隊嘅基礎：市民信任部門，唔係因為部門永遠唔出錯，而係因為部門會誠實面對同改正。
      """,
      ["如果誠信同效率有衝突，你會點揀？",
       "你點處理同事嘅不誠實行為？",
       "你覺得誠信可以點樣培訓？"],
      """
【三段式：定義 → 例子 → 重要性】
1. 唔隱瞞 + 唔濫用 + 一致
2. 一次具體實踐
3. 紀律部隊基礎
      """),

    q("personal",
      "講一次你主動承認錯誤嘅經歷。",
      """
長官，我記得有一次［具體錯誤］，當時我可以選擇唔講，但我決定主動承認。

長官，我嘅做法係：核實錯誤範圍；通知受影響嘅人；提出修正方案；加設預防措施。結果［具體結果］。

長官，我明白越早承認，影響越細。如果等到別人發現，唔止影響更大，仲會失去信任。入境處工作涉及大量個人資料，主動承認錯誤嘅文化對部門好重要。
      """,
      ["如果承認錯誤會令你受罰，你仲會唔會講？",
       "你點鼓勵團隊成員坦白？",
       "呢件事對你嘅影響係咩？"],
      """
【四段式：錯誤 → 步驟 → 結果 → 反思】
1. 具體講
2. 核實 → 通知 → 修正 → 預防
3. 結果要具體
4. 越早承認，影響越細
      """),

    q("personal",
      "你點應對規則唔清晰嘅情況？",
      """
長官，我有一套步驟：收集資訊，睇下有冇指引；向上司請示；記錄決定同理由；事後檢視。

長官，例如［具體例子］，我遇到規則唔清晰嘅情況，我先查閱相關指引，再向上司請示，並記錄決定依據。結果［具體結果］。

長官，我明白規則唔清晰唔等於可以亂決定。關鍵係「透明」：收集資訊、請示、記錄、檢視，確保自己嘅決定可以解釋。
      """,
      ["如果時間唔容許請示，你會點？",
       "你點確保自己嘅決定可以解釋？",
       "你會點處理事後嘅質疑？"],
      """
【四段式：情境 → 步驟 → 原則 → 反思】
1. 規則唔清晰
2. 收集資訊 → 請示 → 記錄 → 檢視
3. 原則：透明
4. 請示意識 + 記錄習慣
      """),

    q("personal",
      "講一次你幫助新同事適應工作嘅經歷。",
      """
長官，我記得有一次［具體情境］，一位新同事［具體困難］。

長官，我嘅做法係：了解對方困難；示範一次；讓對方試做；定期跟進。結果［具體結果］。

長官，我明白幫助唔在於代做，而在於令對方有信心自己做。呢種態度，我認為對入境處團隊傳承好重要。
      """,
      ["如果新同事學得慢，你會點？",
       "你點平衡自己工作同支援他人？",
       "你覺得新人最需要咩支援？"],
      """
【四段式：情境 → 做法 → 結果 → 反思】
1. 新同事嘅困難
2. 了解 → 示範 → 指導 → 跟進
3. 結果要具體
4. 幫助唔在於代做
      """),

    q("personal",
      "你點看待「問問題」？你係咪一個願意提問嘅人？",
      """
長官，我認為「問問題」係負責任嘅表現，但要有準備。

長官，我嘅做法係：先自己查資料；整理好問題；問完之後記錄答案。例如［具體例子］，我遇到唔清楚嘅地方，先查指引，再整理問題請教上司，並記錄答案。結果［具體結果］。

長官，我明白唔好怕問基本問題，但亦唔好將「問」當成「唔想查」。有準備嘅提問，先係對自己同對方時間嘅尊重。
      """,
      ["如果問題顯得好基本，你會唔會問？",
       "你點確保問題問得精準？",
       "你點鼓勵同事提問？"],
      """
【三段式：立場 → 做法 → 反思】
1. 問問題係負責任
2. 先查 → 整理 → 記錄
3. 唔好怕基本，但要有準備
      """),

    q("personal",
      "講一次你要喺資訊不足嘅情況下作決定嘅經歷。",
      """
長官，我記得有一次［具體情境，例如：活動前兩日供應商臨時取消］，我手上資訊有限：唔知有冇替代供應商、唔知預算可唔可以調整、唔知上司會唔會批准。

長官，我嘅做法係：第一，列出已知同未知；第二，針對最關鍵嘅未知立即行動；第三，同時準備兩個方案；第四，向上司報告我嘅判斷同建議，並說明如果資訊有變我會點調整。結果［具體結果］。

長官，呢件事令我明白，資訊不足唔係唔決定嘅理由，而係要清楚說明自己嘅假設同風險，並保持彈性。入境處前線經常要喺有限資訊下作判斷，呢種「有根據嘅果斷」我認為非常重要。
      """,
      ["如果你嘅假設後來證明錯咗，你會點？",
       "你點樣決定幾時要請示上司？",
       "你覺得「果斷」同「魯莽」嘅分別係咩？"],
      """
【四段式：情境 → 步驟 → 結果 → 反思】
1. 資訊不足
2. 已知/未知 → 關鍵行動 → 兩個方案 → 報告
3. 結果
4. 有根據嘅果斷
      """),

    q("personal",
      "講一次你要同時處理多項緊急任務嘅經歷。",
      """
長官，我記得有一次［具體情境］，同時要處理多項緊急任務。

長官，我嘅做法係：第一，用兩分鐘列出所有任務嘅截止時間同影響範圍；第二，分辨「必須親自做」同「可以請人協助」；第三，同相關人溝通我嘅安排同預計完成時間；第四，逐項處理，並喺完成後更新進度。結果［具體結果］。

長官，呢件事令我明白，同時處理多項任務嘅關鍵唔係「做得快」，而係「分得清」——分清先後、分清責任、分清幾時要求助。
      """,
      ["如果所有任務都係「必須親自做」，你點揀？",
       "你點樣避免喺忙亂中出錯？",
       "你點樣同上司交代進度？"],
      """
【四段式：情境 → 四步 → 結果 → 反思】
1. 多項緊急任務
2. 列表 → 分類 → 溝通 → 更新
3. 結果
4. 分得清
      """),

    q("personal",
      "你點樣處理同事對你嘅負面評價？",
      """
長官，我記得有一次［具體情境］，同事同我講，覺得我喺會議上太強勢，令其他人唔敢發言。我當下有點意外，因為我以為自己只係「推進進度」。

長官，我嘅處理步驟係：第一，先聽完整，唔打斷；第二，問具體例子，了解對方觀察到咩；第三，自我檢視，睇下係咪真係有呢個問題；第四，如果係，提出具體改法；第五，下次會議後主動問同事有冇改善。結果［具體結果］。

長官，呢件事令我明白，負面評價雖然唔好受，但係最直接嘅改善線索。入境處工作講求團隊合作，願意接受批評並用行動改善，係維持團隊信任嘅關鍵。
      """,
      ["如果負面評價唔準確，你會點回應？",
       "你點樣區分「有建設性嘅批評」同「惡意攻擊」？",
       "你最近一次主動問同事對你嘅意見係幾時？"],
      """
【五步框架】
1. 聽 2. 問例子 3. 自檢 4. 改法 5. 跟進
      """),

    q("personal",
      "講一次你要向公眾或客戶解釋一個佢哋唔鍾意嘅決定。",
      """
長官，我記得有一次［具體情境，例如：要通知客戶申請唔獲批准］。

長官，我嘅做法係：第一，先確認自己清楚決定嘅依據同程序；第二，用簡單語言解釋決定同原因，避免術語；第三，明確講出對方嘅權利同下一步；第四，保持尊重，唔好因為對方唔高興而動搖程序，亦唔好因為要堅持程序而忽略對方感受。結果［具體結果］。

長官，呢件事令我明白，解釋唔受歡迎嘅決定，關鍵係「清楚 + 尊重 + 提供下一步」。入境處每日都要處理簽證拒批、入境拒絕等決定，呢種溝通能力我認為係主任嘅核心能力之一。
      """,
      ["如果對方情緒失控，你會點？",
       "你點樣確保自己嘅解釋準確？",
       "如果對方要求你「通融」，你會點回應？"],
      """
【四步框架】
1. 確認依據 2. 簡單解釋 3. 權利/下一步 4. 尊重
      """),

    q("personal",
      "你點樣理解「保密」？講一次你點樣處理敏感資料。",
      """
長官，我理解「保密」包含三層：第一，唔好查閱同職務無關嘅資料；第二，唔好向無權限嘅人透露；第三，唔好喺非安全渠道傳送。

長官，我記得有一次［具體情境］。我嘅做法係：第一，只查閱處理個案所需嘅資料；第二，唔喺公共地方討論個案；第三，文件用完即鎖好或碎毀；第四，如果需要傳送，使用指定安全渠道。結果［具體結果］。

長官，我認為保密唔係「唔講就係」，而係「有意識咁管理資料嘅接觸、傳送同儲存」。入境處處理大量個人資料同執法資訊，保密意識係維持公眾信任同國家安全嘅基礎。
      """,
      ["如果同事喺公開場合討論個案，你會點？",
       "你點樣確保自己唔會無意中洩露資料？",
       "你覺得部門可以點加強保密培訓？"],
      """
【三層 + 例子】
1. 查閱 / 透露 / 傳送
2. 具體做法
3. 定義：有意識管理
      """),

    # ========================================================
    # SECTION 3: SITUATION
    # ========================================================

    q("situation",
      "依家要去餐廳捉非法勞工，你當我係你嘅隊員，同我brief一次。",
      """
長官，明白。以下係行動簡報，我會分五部分講：目標、環境、分工、程序、安全。

第一，目標同背景。我哋今日嘅目標係［餐廳位置］，情報顯示有［目標人物特徵］涉嫌從事［工種］。情報來源係［市民舉報／線人／跨部門通報］，我哋已初步核實［具體事實］。

第二，環境評估。呢間餐廳有［前門／後門／廚房出口］，營業時間係［時段］，預計在場顧客約［人數］。附近有［其他商舖／住宅］，要注意唔好影響無關市民。

第三，分工。［隊員 A］負責截停目標人物並核實身份；［隊員 B］負責蒐證，包括拍攝現場環境同記錄對話；［隊員 C］負責把守後門，防止目標逃走；我負責現場指揮同對外聯絡。各隊員要定時向我報告位置同進度。

第四，拘捕後程序。核實身份 → 通知支援／上級 → 帶回警署或入境處辦公室 → 記錄證物同證人資料 → 安排翻譯（如需要）。

第五，安全注意事項。避免同目標發生肢體衝突；注意廚房利器同熱水；留意有冇同黨在場；如果現場有顧客拍攝，唔好阻止，但提醒同事保持專業。

長官，以上係簡報，請問有冇問題或補充？
      """,
      ["如果目標人物突然從後門逃走，邊個負責追？",
       "如果餐廳負責人拒絕合作，你會點指令隊員處理？",
       "如果有顧客在場拍攝，你點指示隊員應對？"],
      """
【五段簡報框架】
1. 目標同背景（情報來源、已核實事實）
2. 環境評估（出口、時間、人數）
3. 分工（每人職責 + 報告要求）
4. 拘捕後程序
5. 安全注意事項
結尾：問有冇問題
      """),

    q("situation",
      "兩位同事喺櫃位前爭論交接安排，等候嘅市民收到兩個唔同指示。你會先處理咩？",
      """
長官，我會先處理市民，再處理同事。

第一步，即時向市民提供經核實嘅指示，並簡短道歉：「唔好意思，我哋會統一安排，請你跟我指示。」第二步，分開兩位同事，核對交接紀錄，了解邊個指示正確。第三步，訂明由邊位確認交接，並喺交接紀錄寫清楚。結果［具體結果］。

長官，我明白市民優先係前線工作嘅原則，但同事之間嘅問題亦要根治，唔好只係「滅火」。事後我會同上司檢視交接流程，避免同類事情再發生。
      """,
      ["如果其中一位係資深同事，做法有冇唔同？",
       "你點避免同類事情再發生？",
       "如果市民已經投訴，你會點處理？"],
      """
【三步框架】
1. 先處理市民（核實指示 + 道歉）
2. 再處理同事（分開 + 核對 + 訂明）
3. 根治問題（事後檢視流程）
      """),

    q("situation",
      "自助服務站暫停運作，一位市民話已經輸入咗申請資料。你點答先唔會令佢重複申請？",
      """
長官，我唔會假設份申請已經提交，亦唔會叫市民即刻再交。

我嘅做法係：第一，問市民有冇確認訊息或參考編號；第二，按獲授權方法核實系統紀錄；第三，如果查唔到，清楚解釋跟進安排同預計時間；第四，提醒市民保留任何現有紀錄。結果［具體結果］。

長官，我明白呢個情況嘅關鍵係「唔假設 + 核實 + 保護私隱」。我唔會要求市民喺公開場合講出敏感資料，而係安排合適渠道核實。
      """,
      ["如果佢急住走，你可以即場俾佢咩有用資料？",
       "你點同技術支援交代問題？",
       "如果系統好快恢復，你會點通知市民？"],
      """
【四步框架】
1. 唔假設 2. 核實 3. 跟進 4. 保護私隱
      """),

    q("situation",
      "一位舊同學私訊你，叫你幫手睇吓佢配偶份申請排到邊。你會點覆？",
      """
長官，我會直接拒絕，但會清楚解釋原因同提供正式途徑。

我會咁覆：「我唔可以因為私人關係查個案，但可以話你知正式查詢途徑。」然後我會提供官方查詢方法，例如熱線或網上系統。

長官，我明白拒絕私人請求唔容易，但紀律部隊人員必須避免任何令人質疑公正性嘅行為。即使只係「睇進度」，都已經係利用職權接觸非職務所需嘅資料，違反保密同誠信要求。
      """,
      ["如果你只查進度、唔改資料，問題喺邊？",
       "你點向舊同學解釋而唔傷感情？",
       "如果對方持續要求，你會點？"],
      """
【三步框架】
1. 拒絕 2. 解釋 3. 轉介
      """),

    q("situation",
      "旅客似乎聽唔明你嘅解釋，但一路點頭。你會點確認佢明白？",
      """
長官，我唔會將點頭當作理解或同意。

我嘅做法係：第一，問旅客想用邊種語言；第二，用清楚短句解釋，避免術語；第三，請旅客用自己嘅說話講返下一步；第四，如需要就安排傳譯。結果［具體結果］。

長官，我明白「點頭」可能只係禮貌，唔代表理解。前線同事必須確認對方真正明白，先可以避免誤會同重複申請。
      """,
      ["等傳譯期間，你點向旅客交代進度？",
       "如果冇傳譯可用，你會點做？",
       "你點記錄你已經解釋清楚？"],
      """
【四步框架】
1. 唔假設 2. 問語言 3. 請對方講返 4. 安排傳譯
      """),

    q("situation",
      "一位市民大聲投訴等候時間太長，其他市民開始鼓譟。你會點處理？",
      """
長官，我會分三步：穩定情緒、維持秩序、檢視流程。

第一步，保持冷靜，簡短承認感受：「我明白你等咗好耐，我哋會盡快處理。」第二步，請同事協助維持秩序，並向其他市民交代預計時間。第三步，事後檢視流程，睇下有冇可以加快嘅地方。結果［具體結果］。

長官，我明白投訴人嘅情緒會影響其他市民，所以必須快速穩定場面，但同時唔可以為咗平息情緒而亂承諾。
      """,
      ["如果對方要求見上司，你會點？",
       "你點平衡投訴人同其他市民嘅需要？",
       "事後你會點記錄同跟進？"],
      """
【三步框架】
1. 穩定情緒 2. 維持秩序 3. 檢視流程
      """),

    q("situation",
      "你發現同事將一份含個人資料嘅文件放喺當眼位置。你會點做？",
      """
長官，我會即時處理，再私下提醒。

第一步，將文件遮蓋或移去安全位置；第二步，私下通知同事，講清楚風險；第三步，嚴重或重複就上報。結果［具體結果］。

長官，我明白即時處理係為咗防止資料外洩，私下提醒係為咗對事不對人，上報係為咗部門聲譽同公眾信任。
      """,
      ["如果同事唔覺得有問題，你會點？",
       "你點確保自己唔會犯同類錯誤？",
       "你覺得部門可以點改善？"],
      """
【三步框架】
1. 即時：遮蓋文件
2. 私下：提醒同事
3. 上報：嚴重或重複
      """),

    q("situation",
      "一位申請人嘅文件唔齊全，但佢話已經問過同事可以後補。你會點處理？",
      """
長官，我會先核實，再清楚解釋，最後記錄。

第一步，核實申請人所講嘅安排，睇下有冇紀錄；第二步，如果冇紀錄就解釋要求同原因；第三步，記錄情況，並通知相關同事。結果［具體結果］。

長官，我明白呢個情況嘅關鍵係「核實 + 一致」。如果確實係同事講錯，我會向上司反映，避免同類情況再發生。
      """,
      ["如果佢情緒激動，你會點？",
       "你點避免同同事講法唔一致？",
       "如果確實係同事講錯，你會點跟進？"],
      """
【三步框架】
1. 核實 2. 解釋 3. 記錄
      """),

    q("situation",
      "你喺口岸遇到一位旅客證件即將到期，佢好緊張。你會點處理？",
      """
長官，我會先確認，再解釋，最後轉介。

第一步，確認旅客證件狀態；第二步，清楚講解可行選項，例如續期或相關安排；第三步，提醒盡快處理，並提供相關資訊。結果［具體結果］。

長官，我明白旅客緊張係因為擔心無法出入境，所以解釋要清楚、具體，並確保佢知道下一步。
      """,
      ["如果佢要求通融，你會點回應？",
       "你點確保佢明白後續步驟？",
       "如果涉及其他部門，你會點轉介？"],
      """
【三步框架】
1. 確認 2. 解釋 3. 轉介
      """),

    q("situation",
      "你發現自己俾市民嘅指示可能講錯咗。你會點做？",
      """
長官，我會即時更正，並向上司報告。

第一步，核實正確指示；第二步，盡快聯絡市民更正；第三步，向上司報告；第四步，記錄避免同事重複。結果［具體結果］。

長官，我明白越早更正，影響越細。如果市民已經離開，我會通知上司，並按程序跟進。
      """,
      ["如果市民已經離開，你會點？",
       "你點向市民解釋錯誤？",
       "你點防止同類錯誤？"],
      """
【四步框架】
1. 核實 2. 更正 3. 報告 4. 記錄
      """),

    q("situation",
      "兩位市民同時聲稱自己先排隊，現場冇清晰紀錄。你會點處理？",
      """
長官，我會先分開兩人，再按現場情況安排。

第一步，分開兩位市民，避免衝突；第二步，根據現場情況安排，例如請其他市民或同事提供資訊；第三步，解釋安排原因。結果［具體結果］。

長官，我明白呢個情況冇完美答案，但關鍵係「公平 + 透明」。事後我會檢視排隊安排，睇下有冇改善空間。
      """,
      ["如果其中一方堅持唔讓，你會點？",
       "你點避免其他人仿效？",
       "事後你會點改善排隊安排？"],
      """
【三步框架】
1. 分開 2. 安排 3. 解釋
      """),

    q("situation",
      "你發現系統顯示嘅資料同市民手上文件唔一致。你會點做？",
      """
長官，我會先停一停，核對兩邊資料，再請示或轉介。

第一步，核對兩邊來源；第二步，唔會即刻假設邊個正確；第三步，請示上司或技術支援；第四步，向市民解釋跟進安排。結果［具體結果］。

長官，我明白資料不一致可能涉及系統錯誤或文件問題，必須謹慎處理，避免影響市民權益。
      """,
      ["如果時間緊迫，你會點決定？",
       "你點記錄呢個差異？",
       "你點避免同類差異再出現？"],
      """
【四步框架】
1. 停 2. 核對 3. 請示 4. 解釋
      """),

    q("situation",
      "一位同事請你幫佢代簽一份文件，話只係例行程序。你會點回應？",
      """
長官，我會禮貌拒絕，並解釋原因。

我會咁講：「代簽唔符合程序，亦可能影響紀錄嘅準確性。建議你按正常程序處理。」結果［具體結果］。

長官，我明白拒絕同事請求唔容易，但代簽涉及誠信同程序問題，必須堅持。如果對方持續要求，我會向上司反映。
      """,
      ["如果對方話你唔夠團隊精神，你會點？",
       "你點向主管反映？",
       "你覺得點樣可以避免同類請求？"],
      """
【三步框架】
1. 拒絕 2. 建議 3. 堅持
      """),

    q("situation",
      "你喺處理申請時發現一項你可能唔應該見到嘅個人資料。你會點做？",
      """
長官，我會即時停止查閱，並向上司報告。

第一步，停止查閱；第二步，向上司報告；第三步，唔會記錄或討論；第四步，檢視點解會見到。結果［具體結果］。

長官，我明白呢個情況涉及私隱同權限，必須立即處理，並檢視系統權限設定，避免同類情況再發生。
      """,
      ["如果上司叫你唔好理，你會點？",
       "你點確保自己唔會記住呢啲資料？",
       "你覺得部門可以點改善權限設定？"],
      """
【四步框架】
1. 停止 2. 報告 3. 保密 4. 檢視
      """),

    q("situation",
      "一位市民要求你用私人手機幫佢影低文件，話會快啲。你會點回應？",
      """
長官，我會清楚拒絕，並解釋原因。

我會咁講：「我唔可以用私人裝置處理工作資料，會安排正式渠道幫你。」結果［具體結果］。

長官，我明白市民可能只想快啲，但私人裝置處理工作資料涉及保密同資安風險，必須堅持。
      """,
      ["如果市民話唔介意，你會點？",
       "你點解釋而唔令對方覺得被拒？",
       "你覺得點樣可以加快正式流程？"],
      """
【三步框架】
1. 拒絕 2. 替代 3. 堅持
      """),

    q("situation",
      "你發現一位同事連續幾日情緒低落，影響工作。你會點做？",
      """
長官，我會先關心，再按需要反映。

第一步，私下關心同事，了解情況；第二步，鼓勵尋求支援；第三步，如果影響工作或安全，向主管反映。結果［具體結果］。

長官，我明白關心同尊重私隱要平衡，所以會先私下溝通，唔會喺公開場合討論。
      """,
      ["如果同事唔想講，你會點？",
       "你點平衡關心同尊重私隱？",
       "你覺得部門可以提供咩支援？"],
      """
【三步框架】
1. 關心 2. 鼓勵 3. 反映
      """),

    q("situation",
      "一位市民要求你優先處理佢嘅申請，話自己好急。你會點回應？",
      """
長官，我會先了解，再按程序處理。

第一步，了解市民情況；第二步，如果有正式機制就協助；第三步，如果冇就解釋安排。結果［具體結果］。

長官，我明白市民著急，但優先處理必須有機制同一致性，否則對其他市民唔公平。
      """,
      ["如果對方情緒激動，你會點？",
       "你點避免其他人覺得唔公平？",
       "你覺得現行機制有冇改善空間？"],
      """
【三步框架】
1. 了解 2. 按程序 3. 公平
      """),

    q("situation",
      "你喺櫃位發現一位市民嘅證件似乎係偽造。你會點處理？",
      """
長官，我會保持冷靜，按程序處理。

第一步，保持冷靜；第二步，通知上司或相關同事；第三步，確保其他市民服務不受影響；第四步，事後記錄。結果［具體結果］。

長官，我明白呢個情況涉及安全同執法，必須謹慎處理，唔好打草驚蛇，亦要保護自己同同事安全。
      """,
      ["如果市民否認，你會點？",
       "你點保護自己同同事安全？",
       "事後你會點記錄？"],
      """
【四步框架】
1. 冷靜 2. 通知 3. 服務 4. 記錄
      """),

    q("situation",
      "你同同事對一個個案嘅處理方法有分歧，市民喺旁邊等候。你會點做？",
      """
長官，我會先處理市民，再私下討論。

第一步，暫停爭論，俾市民清晰下一步；第二步，私下討論；第三步，仍然分歧就請示上司。結果［具體結果］。

長官，我明白市民面前爭論會影響部門形象，所以必須先處理市民，再處理分歧。
      """,
      ["如果同事堅持己見，你會點？",
       "你點向市民交代？",
       "事後你會點修補同同事嘅關係？"],
      """
【三步框架】
1. 市民優先 2. 私下討論 3. 請示
      """),

    q("situation",
      "你被指派帶隊去一間懷疑聘用非法勞工嘅餐廳。出發前你會點準備？",
      """
長官，我會從情報、分工、風險、裝備、協調五方面準備。

第一，情報：核實目標人物特徵、餐廳位置、營業時間、情報來源。
第二，分工：清楚每位隊員嘅職責同報告要求。
第三，風險：評估現場環境、目標人數、逃走路線、同黨可能性。
第四，裝備：檢查證件、記錄工具、通訊設備。
第五，協調：通知相關支援單位，訂明緊急聯絡方法。結果［具體結果］。

長官，我明白行動前準備越充分，行動中風險越低。行動完成後，我會同隊員做 debrief，檢視成效同改善空間。
      """,
      ["如果情報顯示目標人物有同黨在附近，你會點調整部署？",
       "如果餐廳正在營業且有大量顧客，你會點控制場面？",
       "行動完成後，你會點向隊員做 debrief？"],
      """
【五方面框架】
1. 情報 2. 分工 3. 風險 4. 裝備 5. 協調
      """),

    q("situation",
      "一位市民喺櫃位前突然暈倒，你會點處理？",
      """
長官，我會分四步處理：即時安全、求助、維持服務、事後跟進。

第一，即時安全：確保市民安全，扶佢坐低或平躺，唔好隨便移動；叫同事清理周圍空間。
第二，求助：立即叫同事打 999 或通知部門急救人員；通知上司。
第三，維持服務：安排其他同事繼續處理櫃位服務，避免影響其他市民。
第四，事後跟進：記錄事件經過，配合救護人員，事後檢視流程。結果［具體結果］。

長官，我認為處理突發事件嘅關鍵係：先救人、再維持秩序、後記錄檢視。
      """,
      ["如果暈倒嘅市民係長者或有已知病歷，你會點調整？",
       "如果現場冇同事受過急救訓練，你會點？",
       "你覺得櫃位可以點預防同類事件？"],
      """
【四步框架】
1. 即時安全 2. 求助 3. 維持服務 4. 事後跟進
      """),

    q("situation",
      "你發現一位同事喺網上發表咗可能違反公務員守則嘅言論，你會點做？",
      """
長官，我會分三步處理：先核實、再提醒、後按需要上報。

第一，核實：確認言論內容同背景，睇下係咪真係違反守則。
第二，提醒：如果言論明顯有問題，私下同同事講我觀察到嘅情況同可能影響，建議佢考慮刪除或澄清。
第三，上報：如果言論涉及洩密、歧視、或同事拒絕處理，向上司反映。結果［具體結果］。

長官，我認為處理呢類情況嘅關鍵係：對事不對人、先私下後正式、以部門聲譽同公眾信任為重。
      """,
      ["如果同事話「私人時間唔關你事」，你會點回應？",
       "你點樣區分「個人意見」同「違反守則」？",
       "你覺得部門可以點加強同事對社交媒體守則嘅認識？"],
      """
【三步框架】
1. 核實 2. 私下提醒 3. 按需要上報
      """),

    q("situation",
      "一位旅客喺口岸聲稱自己係難民，要求唔好遣返佢。你會點處理？",
      """
長官，我會保持冷靜，按程序處理，並確保旅客明白自己嘅權利同下一步。

第一，確認旅客身份同證件狀態，記錄佢嘅聲稱。
第二，通知上司同相關單位，因為呢類個案涉及複雜法律程序。
第三，向旅客解釋香港有免遣返聲請機制，佢可以按程序提出申請，並須遵守指定條件。
第四，確保旅客明白下一步，提供相關資訊；如語言不通，安排傳譯。結果［具體結果］。

長官，我認為處理呢類個案嘅關鍵係：冷靜、按程序、清楚解釋、確保旅客明白權利同義務。
      """,
      ["如果旅客情緒激動，你會點？",
       "你點樣確保自己嘅解釋準確？",
       "你覺得前線同事需要咩支援處理呢類個案？"],
      """
【四步框架】
1. 確認身份/記錄 2. 通知上司/相關單位 3. 解釋機制/權利 4. 確保明白/傳譯
      """),

    q("situation",
      "你發現系統出現故障，影響大量市民嘅申請處理，你會點做？",
      """
長官，我會分四步處理：即時通知、維持服務、記錄影響、事後檢視。

第一，即時通知：立即通知上司同技術支援，說明故障情況同影響範圍；通知櫃位同事。
第二，維持服務：如果系統完全不能用，安排手動處理緊急個案，向市民解釋情況同預計恢復時間。
第三，記錄影響：記錄故障時間、影響範圍、受影響市民數量、臨時措施。
第四，事後檢視：系統恢復後，協助檢視故障原因同應變流程。結果［具體結果］。

長官，我認為處理系統故障嘅關鍵係：快通知、穩服務、清記錄、後檢視。
      """,
      ["如果市民因為故障而鼓譟，你會點？",
       "你點樣決定邊啲服務優先恢復？",
       "你覺得部門可以點預防同類故障？"],
      """
【四步框架】
1. 即時通知 2. 維持服務 3. 記錄影響 4. 事後檢視
      """),

    q("situation",
      "你被指派處理一宗投訴，投訴人要求你即刻答覆，但你仲未掌握全部事實。你會點回應？",
      """
長官，我會禮貌但堅定咁回應，唔會喺事實未清楚前作承諾或判斷。

我會咁講：「我明白你希望盡快有答覆。為咗確保我俾你嘅資訊準確，我需要先核實［具體事項］。我預計喺［時間］內可以回覆你，期間我會保持同你聯絡。」

然後我會：第一，即刻核實關鍵事實；第二，如果時間容許，向上司請示；第三，喺承諾時間內回覆，即使未完全解決，亦會交代進度同下一步。結果［具體結果］。

長官，我認為處理投訴嘅關鍵係：唔好為咗平息情緒而亂承諾、唔好為咗程序而忽略對方感受、承諾咗就要做到。
      """,
      ["如果投訴人拒絕等待，你會點？",
       "你點樣確保自己嘅回覆準確？",
       "如果核實後發現部門真有錯，你會點？"],
      """
【三步框架】
1. 禮貌回應/說明需要核實 2. 核實/請示 3. 準時回覆/交代進度
      """),

    # ========================================================
    # SECTION 4: DEPARTMENT
    # ========================================================

    q("department",
      "有人以為入境處只係負責過關。你會用一個香港家庭嘅例子點解釋？",
      """
長官，一個香港家庭由小朋友出世開始，就會接觸到入境處嘅出生登記服務；之後申領身份證、申請特區護照，又會用到入境處嘅服務；到一家人出遊，口岸嘅出入境檢查係旅程入面另一個環節；如果請外傭，仲涉及簽證審批。

長官，所以入境處嘅工作唔止「過關」，而係貫穿市民由出生到離世嘅多個階段。呢種廣泛嘅服務範圍，正正係我選擇投考入境處嘅原因之一。
      """,
      ["揀其中一項，解釋點解資料準確對市民咁重要。",
       "你覺得邊一項服務最常被誤解？",
       "你會點向小朋友解釋入境處嘅工作？"],
      """
【家庭生命周期框架】
1. 出生：出生登記
2. 成長：身份證、護照
3. 出遊：口岸查驗
4. 外傭：簽證審批
      """),

    q("department",
      "點解公眾要分清「口岸通」同 e-道？試用一句說話向旅客解釋。",
      """
長官，「口岸通」幫你出發前了解口岸繁忙情況，方便揀路線；e-道就係合資格旅客到口岸後用嚟辦理出入境手續嘅自助通道。

長官，我明白呢兩個名容易混淆，所以向旅客解釋時會強調「出發前」同「到口岸後」嘅分別，並提醒旅客使用前要核對資格。
      """,
      ["如果平台顯示唔繁忙，可唔可以保證旅客幾分鐘內過關？",
       "你覺得呢兩個名容易混淆嗎？",
       "你會點向長者解釋？"],
      """
【兩層框架】
1. 口岸通：出發前資訊
2. e-道：到口岸後手續
      """),

    q("department",
      "喺口岸遇到旅客同時問護照查驗同貨品申報，你點分清部門角色？",
      """
長官，我會先答自己能核實嘅部分，再清楚轉介另一部分。

長官，旅客嘅出入境手續屬入境處範疇，貨品申報就應向海關查詢。如果我唔肯定應該轉介去邊，我會請示上司或查閱相關指引，避免俾錯指示。
      """,
      ["如果你唔肯定應該轉介去邊，下一步係咩？",
       "你點避免俾錯指示？",
       "你覺得跨部門指示可以點改善？"],
      """
【兩層框架】
1. 入境處：出入境手續
2. 海關：貨品申報
      """),

    q("department",
      "管理及支援部有咩職責？",
      """
長官，據我理解，管理及支援部主要負責四方面：人事及行政管理、財務及物資管理、資訊科技及系統支援、培訓及發展。

長官，我認為呢四方面對前線工作缺一不可：人事行政確保人手安排；財務物資確保資源充足；資訊科技確保系統穩定；培訓發展確保同事專業水平。
      """,
      ["你覺得邊一項對前線最重要？",
       "如果培訓不足，會點影響執法？",
       "你點理解「支援」嘅角色？"],
      """
【四項框架】
1. 人事行政 2. 財務物資 3. 資訊科技 4. 培訓發展
      """),

    q("department",
      "遣送及訴訟部做啲乜？",
      """
長官，據我理解，遣送及訴訟部主要負責四方面：處理免遣返聲請個案、處理相關訴訟、制定策略、執行遣送及遞解程序。

長官，我認為呢個部門嘅工作涉及人權、法律同資源平衡，需要同事既熟悉程序，又有同理心同判斷力。
      """,
      ["你覺得最難處理嘅係邊部分？",
       "點平衡人權同效率？",
       "你點向市民解釋呢個部門嘅工作？"],
      """
【四項框架】
1. 免遣返聲請個案 2. 相關訴訟 3. 策略制定 4. 遣送及遞解
      """),

    q("department",
      "What's the duty of enforcement team?",
      """
Sir/Madam, the enforcement team has four main duties: investigating immigration offences, prosecution work, deportation and removal, and detention centre operations.

Sir/Madam, I believe the most challenging part is balancing investigation effectiveness with human rights and procedural fairness. Enforcement work requires officers to be firm on the law but professional in their conduct.
      """,
      ["Which duty do you think is most challenging?",
       "How does the team balance investigation and human rights?",
       "What skills are needed for this team?"],
      """
【Four-duty framework】
1. Investigate offences 2. Prosecution work 3. Deportation & removal 4. Detention centre operations
      """),

    q("department",
      "What are the three main divisions of the Immigration Department?",
      """
Sir/Madam, the three main divisions are Immigration Control, Visa & Documentation, and Civil Registration.

Sir/Madam, each division covers a distinct but connected area: Immigration Control handles border clearance, Visa & Documentation handles visa and travel document processing, and Civil Registration handles birth, marriage and death registration. Together they cover the full lifecycle of residents and visitors.
      """,
      ["Which division interests you most?",
       "How do they work together?",
       "What is the role of Civil Registration?"],
      """
【Three-division framework】
1. Immigration Control 2. Visa & Documentation 3. Civil Registration
      """),

    q("department",
      "入境事務處嘅組織架構係點樣？",
      """
長官，據我理解，入境事務處主要由七個部門組成：管制部、執法部、簽證及政策部、個人證件部、遣送審理及訴訟部、資訊系統部，以及管理及支援部。

長官，我認為呢七個部門各有分工，但互相配合：管制部負責口岸查驗；執法部負責調查同執法；簽證及政策部負責簽證審批同政策制定；個人證件部負責身份證同護照簽發；遣送審理及訴訟部負責免遣返聲請同遣送；資訊系統部負責系統支援；管理及支援部負責人事、財務、培訓等。
      """,
      ["邊個部門負責身份證？",
       "邊個部門負責免遣返聲請？",
       "你覺得邊個部門最前線？"],
      """
【七部門框架】
1. 管制部 2. 執法部 3. 簽證及政策部 4. 個人證件部
5. 遣送審理及訴訟部 6. 資訊系統部 7. 管理及支援部
      """),

    q("department",
      "Name the six branches under the Control Division.",
      """
Sir/Madam, the six branches are Airport Division, Harbour Division, Boundary (Rail) Division, Boundary (Vehicles) Division, Boundary (Passenger) Division, and Control Support Section.

Sir/Madam, Airport Division deals with airport clearance, Harbour Division deals with sea ports, and the three Boundary divisions deal with land crossings by rail, vehicles and passengers respectively. Control Support Section provides support to the operational branches.
      """,
      ["Which branch deals with the airport?",
       "What does Control Support Section do?",
       "Which branch is busiest?"],
      """
【Six-branch framework】
1. Airport 2. Harbour 3. Boundary (Rail)
4. Boundary (Vehicles) 5. Boundary (Passenger) 6. Control Support Section
      """),

    q("department",
      "入境處有幾多個員工？",
      """
長官，據我理解，入境事務處目前約有 8,712 名員工，其中入境事務隊人員約 7,221 人，文職人員約 1,505 人。

長官，我認為文職人員對部門運作同樣重要，因為佢哋負責行政、財務、資訊科技等支援工作，令前線同事可以專注執法同服務。
      """,
      ["你覺得人手足夠嗎？",
       "點解文職人員咁重要？",
       "如果人手不足，你會點應對？"],
      """
【數字框架】
1. 總數：約 8,712
2. 隊員：約 7,221
3. 文職：約 1,505
      """),

    q("department",
      "有咩人事辦事處？",
      """
長官，據我理解，入境事務處設有六間人事辦事處：港島、九龍、將軍澳、火炭、屯門、元朗。

長官，我認為分散喺唔同地區係為咗方便市民就近辦理身份證同相關服務，減少跨區奔波。
      """,
      ["你覺得邊區最需要？",
       "點解要分散咁多區？",
       "你點向市民介紹？"],
      """
【六區框架】
1. 港島 2. 九龍 3. 將軍澳 4. 火炭 5. 屯門 6. 元朗
      """),

    q("department",
      "香港有幾司幾局？",
      """
長官，據我理解，香港特別行政區政府設有三司十五局。

長官，三司包括政務司、財政司、律政司；十五局包括保安局、入境事務處所屬嘅政策局等。我認為理解政府架構有助前線同事明白部門喺整體政策中嘅位置。
      """,
      ["你講得出邊幾個局？",
       "邊個局同入境處最相關？",
       "三司同十五局點分工？"],
      """
【三司十五局框架】
1. 三司：政務、財政、律政
2. 十五局：保安局最相關
      """),

    q("department",
      "公務員事務局局長係邊個？",
      """
長官，據我理解，現任公務員事務局局長係楊何蓓茵女士。

長官，公務員事務局負責公務員嘅管理同發展，包括招聘、培訓、薪酬同紀律等，對入境處嘅人事管理有直接影響。
      """,
      ["佢負責咩政策？",
       "你點知呢個資訊？",
       "你覺得公務員事務局對入境處有咩影響？"],
      """
【人物 + 職能框架】
1. 人物：楊何蓓茵
2. 職能：公務員管理
      """),

    q("department",
      "對香港政府嘅架構熟唔熟悉？",
      """
長官，我對香港政府架構有基本認識。香港特別行政區政府由行政長官領導，三司統籌方向，十五局分工執行政策。入境事務處直屬保安局。

長官，我認為紀律部隊包括警務處、消防處、懲教署、入境事務處、香港海關同政府飛行服務隊。理解呢個架構有助我明白部門之間嘅協作關係。
      """,
      ["行政長官嘅角色係咩？",
       "三司同十五局點協調？",
       "紀律部隊包括邊啲部門？"],
      """
【三層架構】
1. 行政長官
2. 三司十五局
3. 紀律部隊 + 獨立機構
      """),

    q("department",
      "點睇官員問責制度？",
      """
長官，我認為官員問責制度係香港特區政府提升管治水平嘅重要機制。問責制度針對政治官員，部門責任制就擴展到部門首長。

長官，我認為問責嘅核心係「承擔 + 改善」：官員要對政策決定負責，部門首長要對部門運作負責，前線同事要對自己嘅執行負責。清晰嘅問責文化有助維持公眾信任。
      """,
      ["你覺得問責制度有效嗎？",
       "如果政策失敗但官員唔認錯，你會點睇？",
       "前線同事點樣體現問責？"],
      """
【兩層框架】
1. 政治問責
2. 部門責任
結尾：問責 = 承擔 + 改善
      """),

    q("department",
      "施政報告邊啲政策關入境處事？",
      """
長官，據我理解，施政報告中有多項政策同入境處直接相關：維護國家安全、邊境管制及便利通關、人才引入計劃、大灣區及北部都會區發展。

長官，我認為呢啲政策反映入境處嘅工作唔止係前線查驗，仲涉及國家安全、經濟發展同區域合作。前線同事必須理解政策背景，先可以準確執行同向市民解釋。
      """,
      ["你覺得邊項最影響前線？",
       "你點向市民解釋？",
       "你覺得仲有咩政策值得關注？"],
      """
【四項框架】
1. 國家安全 2. 邊境管制及通關 3. 人才引入 4. 大灣區 / 北部都會區
      """),

    q("department",
      "對免遣返聲請有咩認識？",
      """
長官，據我理解，免遣返聲請係指一個人在香港提出要求，避免被遣返或移交到另一個國家，因為佢聲稱如果返回原居地會面對酷刑、不人道或侮辱待遇、迫害或其他嚴重傷害。

長官，香港嘅免遣返聲請機制包括統一審核機制同上訴途徑。我認為制度嘅挑戰係平衡人權保障同資源運用，前線同事需要準確執行程序，同時保持同理心。
      """,
      ["你覺得制度有咩挑戰？",
       "點平衡人權同資源？",
       "你點向市民解釋？"],
      """
【三層框架】
1. 定義
2. 機制：統一審核 + 上訴
3. 挑戰：人權 vs 資源
      """),

    q("department",
      "咁多問題，政府仲搞免遣返聲請咪好差囉？",
      """
長官，我明白市民會有呢個疑問，但我認為問題唔係「應唔應該做」，而係「點樣做得更好」。免遣返聲請制度係一個人權保障機制，香港作為國際城市，有責任遵守國際公約。

長官，我認為改善方向包括：加快審核程序、加強與相關部門協調、確保資源有效運用。前線同事嘅角色係準確執行程序，同時向市民清楚解釋制度嘅目的同限制。
      """,
      ["你覺得點加快審核？",
       "如果資源有限，你會點分配？",
       "你點回應市民不滿？"],
      """
【三層框架】
1. 承認：市民有疑問係正常
2. 解釋：人權保障
3. 改善：加快審核
      """),

    q("department",
      "贊唔贊成起集中營困住佢地？",
      """
長官，我唔贊成呢個做法。第一，人權方面：強制拘禁大批聲請人，等同剝奪自由，違反《世界人權宣言》同國際公約；第二，國際形象方面：會令香港被視為踐踏人權。

長官，我認為更有效嘅做法係加快審核程序、加強與相關國家協調遣返安排、同時確保聲請人喺處理期間嘅基本權利受到保障。
      """,
      ["咁點解決滯留問題？",
       "你覺得 detention 同集中營有咩分別？",
       "你點向支持呢個做法嘅市民解釋？"],
      """
【兩層反對框架】
1. 人權
2. 形象
      """),

    q("department",
      "What is the Quality Migrant Admission Scheme (QMAS)?",
      """
Sir/Madam, QMAS is a points-based immigration programme launched by Hong Kong in 2006 to attract highly skilled or talented individuals from overseas to settle in the city.

Sir/Madam, applicants are assessed on factors such as age, qualifications, work experience and language ability. The scheme aims to enhance Hong Kong's competitiveness as a talent hub.
      """,
      ["What are the eligibility criteria?",
       "How does it differ from TTPS?",
       "What is its impact on Hong Kong?"],
      """
【Three-layer framework】
1. What: points-based
2. How: age, qualifications, experience
3. Why: talent pool
      """),

    q("department",
      "講三個人才吸引計劃。",
      """
長官，據我理解，香港目前主要有三項人才吸引計劃：高端人才通行證計劃（高才通）、優秀人才入境計劃（優才）、非本地畢業生留港／回港就業安排（IANG）。

長官，我認為三項計劃各有針對對象：高才通針對高收入或頂尖大學畢業生；優才針對高技能人才；IANG針對非本地畢業生。前線同事需要熟悉各計劃嘅申請資格同審批要求。
      """,
      ["邊個計劃最受歡迎？",
       "你點向申請人介紹？",
       "你覺得有咩改善空間？"],
      """
【三計劃框架】
1. 高才通 2. 優才 3. IANG
      """),

    q("department",
      "Name two major talent schemes managed by ImmD.",
      """
Sir/Madam, two major talent schemes are the Quality Migrant Admission Scheme (QMAS) and the Top Talent Pass Scheme (TTPS).

Sir/Madam, QMAS is points-based and open to a broad range of talented individuals, while TTPS targets high-income earners and graduates of top universities. Both schemes aim to attract talent to Hong Kong.
      """,
      ["What is the difference between them?",
       "Which one is more effective?",
       "How do you promote them overseas?"],
      """
【Two-scheme framework】
1. QMAS 2. TTPS
      """),

    q("department",
      "幾時出電子簽證？點解要出電子簽證？",
      """
長官，據我理解，入境事務處自 2021 年 12 月 28 日起正式推出電子簽證安排，並於 2022 年 11 月 29 日擴展至所有簽證類別。推出原因係提升便利性、效率同安全性。

長官，我認為電子簽證嘅好處係申請人唔需要親身領取，減少時間同紙張；但同時要照顧唔熟悉科技嘅市民，例如長者，提供協助。
      """,
      ["電子簽證有咩風險？",
       "你點協助長者？",
       "你覺得未來會唔會全面電子化？"],
      """
【三層框架】
1. 時間
2. 原因：便利、效率、安全
3. 平衡：照顧長者
      """),

    q("department",
      "除左護照仲有無其他證件？",
      """
長官，除咗香港特區護照，入境事務處亦簽發多種證件：香港身份證、回港證、簽證身份書，以及往來港澳通行證（由內地簽發，但入境處負責查驗）。

長官，我認為每種證件都有特定用途，前線同事需要清楚區分，先可以準確處理市民申請同查驗。
      """,
      ["你點區分佢哋？",
       "邊種最常用？",
       "你點向旅客解釋？"],
      """
【四證框架】
1. 特區護照 2. 身份證 3. 回港證 4. 簽證身份書
      """),

    q("department",
      "講下有咩簽證你識？",
      """
長官，據我理解，入境事務處處理多種簽證：旅遊／探親簽證、商務簽證、學生簽證、工作簽證、投資／企業家簽證。

長官，我認為每種簽證嘅審批要求同風險評估都唔同，前線同事需要熟悉相關政策同程序。
      """,
      ["邊種最複雜？",
       "你點審核？",
       "你覺得有咩風險？"],
      """
【五簽證框架】
1. 旅遊 2. 商務 3. 學生 4. 工作 5. 投資
      """),

    q("department",
      "有幾多個免簽證國家？",
      """
長官，據我理解，香港特區護照持有人目前可免簽證前往約 174 個國家及地區。

長官，我認為呢個數字反映香港特區護照嘅國際認受性，亦係香港作為國際城市嘅重要優勢。
      """,
      ["你講得出三個嗎？",
       "呢個數字點更新？",
       "你覺得有咩影響？"],
      """
【數字 + 意義框架】
1. 數字：約 174
2. 意義：國際認受性
      """),

    q("department",
      "What types of travel documents does ImmD issue?",
      """
Sir/Madam, the Immigration Department issues the HKSAR Passport, the Document of Identity for Visa Purposes, the Re-entry Permit, and the Seaman's Identity Book.

Sir/Madam, each document serves a specific purpose: the HKSAR Passport is for international travel, the Document of Identity is for those who cannot obtain a passport, the Re-entry Permit is for returning residents, and the Seaman's Identity Book is for seafarers.
      """,
      ["Which one is most common?",
       "What is the DI for?",
       "How do you prevent forgery?"],
      """
【Four-document framework】
1. HKSAR Passport 2. Document of Identity 3. Re-entry Permit 4. Seaman's Identity Book
      """),

    q("department",
      "香港特區護照有效期係幾耐？",
      """
長官，據我理解，香港特區護照一般有效期為 10 年，而兒童護照（16 歲以下）一般為 5 年。

長官，我認為前線同事需要提醒市民檢查護照有效期，避免因過期而影響出行。
      """,
      ["兒童護照呢？",
       "過期點續？",
       "你點提醒市民？"],
      """
【兩類有效期】
1. 成人：10 年
2. 兒童：5 年
      """),

    q("department",
      "香港護照可以免簽證去幾多個國家？講出3個最新可以免簽證去到嘅國家地區。",
      """
長官，據我理解，香港特區護照持有人目前可免簽證前往約 174 個國家及地區。近期新增嘅包括阿爾巴尼亞、亞美尼亞同阿塞拜疆。

長官，我認為呢啲資訊應該以入境處官方公布為準，前線同事需要定期更新知識，先可以向市民提供準確資訊。
      """,
      ["呢啲資訊邊度查？",
       "你點確保準確？",
       "你覺得仲有咩地方值得爭取？"],
      """
【數字 + 例子框架】
1. 數字：約 174
2. 例子：阿爾巴尼亞、亞美尼亞、阿塞拜疆
      """),

    q("department",
      "你覺得香港特區護照可以加入咩防偽特徵？",
      """
長官，我認為可以加入動態 QR Code、區塊鏈驗證、生物特徵晶片等防偽特徵。但要考慮成本效益同私隱保護。

長官，我認為防偽特徵嘅目的唔止係防止偽造，仲要方便前線同事快速核實，同時保護持有人私隱。
      """,
      ["你覺得仲有咩科技可以用？",
       "成本效益點衡量？",
       "你點確保私隱？"],
      """
【三層框架】
1. 動態 QR Code 2. 區塊鏈驗證 3. 生物特徵晶片
      """),

    q("department",
      "智能身份證有咩特點？",
      """
長官，據我理解，智能身份證有以下防偽特點：透明窗口、激光影像、彩色紫外線圖案、觸覺浮雕特徵、彩虹印刷、光學變色油墨、縮微文字印刷。

長官，我認為呢啲特點結合咗視覺、觸覺同科技元素，令偽造難度大大提高，前線同事需要熟悉呢啲特徵以核實證件真偽。
      """,
      ["邊項最難偽造？",
       "你點向市民解釋？",
       "你覺得可以再加咩？"],
      """
【七特點框架】
1. 透明窗口 2. 激光影像 3. 彩色紫外線圖案 4. 觸覺浮雕
5. 彩虹印刷 6. 光學變色油墨 7. 縮微文字印刷
      """),

    q("department",
      "幫手諗吓入境處仲有無更創新的科技應用？",
      """
長官，我認為可以考慮智慧排隊系統、藍牙定位、視像傳譯等。但要考慮可行性、成本同私隱。

長官，我認為創新科技嘅目的係提升效率同旅客體驗，但同時要確保唔會令唔熟悉科技嘅市民被邊緣化。
      """,
      ["你覺得可行嗎？",
       "有咩風險？",
       "你點說服管理層？"],
      """
【三層框架】
1. 智慧排隊 2. 藍牙定位 3. 視像傳譯
      """),

    q("department",
      "入境處新總部喺邊？新總部有咩特點？",
      """
長官，據我理解，入境事務處新總部位於將軍澳寶邑路 61 號，於 2024 年 6 月正式啟用。由「行政大樓」及「執法大樓」組成，引入多項環保、智能及人性化元素。

長官，我認為新總部嘅設計反映部門對工作效率、環保同同事福祉嘅重視。
      """,
      ["你覺得點解要分兩座大樓？",
       "有咩環保元素？",
       "你點向市民介紹？"],
      """
【三層框架】
1. 位置
2. 結構：行政大樓 + 執法大樓
3. 特點：環保、智能、人性化
      """),

    q("department",
      "入境事務主任應具備的特質？",
      """
長官，我認為入境事務主任應具備五項特質：誠信正直、責任感強、冷靜果斷、抗壓能力、團隊合作。

長官，我認為呢五項特質相輔相成：誠信係基礎，責任感係動力，冷靜果斷係判斷力，抗壓能力係穩定性，團隊合作係領導力。
      """,
      ["你覺得自己最符合邊項？",
       "最難培養嘅係邊項？",
       "你點證明？"],
      """
【五特質框架】
1. 誠信正直 2. 責任感 3. 冷靜果斷 4. 抗壓能力 5. 團隊合作
      """),

    q("department",
      "做入境事務處主任要咩特質？",
      """
長官，除咗誠信正直、責任感強、冷靜果斷同抗壓能力，我認為「溝通能力」尤其重要。

長官，因為主任既要向團隊講清楚工作安排，又要向市民解釋決定，溝通能力直接影響工作效率同公眾信任。
      """,
      ["溝通能力點重要？",
       "你點提升？",
       "你點評估自己？"],
      """
【五特質框架】
1. 誠信 2. 責任感 3. 冷靜果斷 4. 抗壓 5. 溝通能力
      """),

    q("department",
      "What is the role of the Immigration Service Institute?",
      """
Sir/Madam, the Immigration Service Institute of Training and Development (ISITD) is the training arm of the Hong Kong Immigration Department, responsible for recruitment, induction, in-service training, and career development.

Sir/Madam, I believe training is important because immigration work is complex and constantly changing. Officers need to be updated on policies, procedures and technology to serve the public effectively.
      """,
      ["Why is training important for immigration officers?",
       "What kind of training is most needed?",
       "How do you evaluate training effectiveness?"],
      """
【Three-layer framework】
1. What: training arm
2. Scope: recruitment, induction, in-service
3. Why: complex work
      """),

    q("department",
      "有無去招聘日？",
      """
長官，我有去過入境事務處嘅招聘日。我了解到部門嘅工作範圍、晉升階梯同培訓安排。

長官，我認為招聘日有助我更具體了解部門文化同工作要求，亦令我更確定自己適合投考。
      """,
      ["你學到咩？",
       "有咩印象深刻？",
       "你覺得招聘日有幫助嗎？"],
      """
【三層框架】
1. 有去過
2. 了解到：工作範圍、晉升、培訓
3. 幫助：了解文化
      """),

    q("department",
      "你點樣理解入境處嘅「執法」同「服務」雙重角色？",
      """
長官，我理解入境處嘅雙重角色係：一方面執行出入境管制、簽證審批、調查非法勞工等執法工作；另一方面提供出生登記、身份證簽發、護照申請等服務。

長官，我認為兩者唔係對立，而係相輔相成。執法係為咗維護香港嘅出入境秩序同國家安全；服務係為咗便利市民同旅客。如果只有執法而冇服務，市民會覺得部門冷漠；如果只有服務而冇執法，秩序同安全就冇保障。

長官，我認為前線同事嘅關鍵能力係：喺執法時保持專業同同理心，喺服務時保持警覺同原則。呢種平衡正正係入境事務主任嘅核心挑戰。
      """,
      ["你覺得邊方面更難拿捏？",
       "如果市民要求你「通融」執法決定，你會點？",
       "你點樣向市民解釋執法嘅必要性？"],
      """
【三層框架】
1. 執法 2. 服務 3. 平衡：專業+同理心
      """),

    q("department",
      "你點樣理解「風險為本」嘅出入境管理？",
      """
長官，我理解「風險為本」係指：根據情報同風險評估，將資源集中喺高風險個案同環節，同時對低風險旅客提供便利。

長官，具體例子包括：對高風險國家或人物加強審查；對經常訪港嘅低風險旅客提供 e-道便利；對簽證申請按風險分類處理。

長官，我認為「風險為本」嘅關鍵係：第一，情報要準確；第二，評估要客觀；第三，要定期檢視風險變化。入境處面對大量旅客同申請，如果唔用風險為本，就會浪費資源或者漏掉風險。
      """,
      ["你點樣避免「風險為本」變成「標籤化」？",
       "如果風險評估出錯，點補救？",
       "你覺得前線同事可以點參與風險評估？"],
      """
【三層框架】
1. 定義 2. 例子 3. 關鍵：情報/客觀/檢視
      """),

    q("department",
      "你點樣理解入境處喺「維護國家安全」方面嘅角色？",
      """
長官，我理解入境處喺維護國家安全方面嘅角色主要包括：第一，出入境管制——防止危害國家安全嘅人士入境或離境；第二，簽證審批——評估申請人嘅國安風險；第三，情報分析——與其他部門合作，識別同跟進風險；第四，反恐合作——參與跨部門反恐機制。

長官，我認為前線同事嘅角色係：保持警覺、按程序核實、及時上報可疑情況。國安唔係只有高層嘅責任，前線同事每日接觸大量旅客同申請，係風險識別嘅第一線。

長官，我認為關鍵係：唔好因為「便利」而忽略「安全」，亦唔好因為「安全」而過度阻礙正常往來。呢個平衡正正係入境事務主任嘅專業判斷所在。
      """,
      ["你點樣識別可疑情況？",
       "如果旅客投訴你「歧視」，你會點回應？",
       "你覺得前線同事需要咩國安培訓？"],
      """
【四角色 + 前線角色】
1. 出入境 2. 簽證 3. 情報 4. 反恐 5. 前線：警覺/核實/上報
      """),

    q("department",
      "你點樣理解入境處嘅「智慧出入境」發展方向？",
      """
長官，我理解「智慧出入境」係指利用科技提升出入境效率、安全同旅客體驗。具體例子包括：e-道、電子簽證、人臉識別、智慧排隊系統、流動應用程式等。

長官，我認為智慧出入境嘅好處係：第一，加快通關；第二，減少人手壓力；第三，提升安全（例如：生物特徵核實）。但同時要考慮：第一，系統穩定性；第二，資安風險；第三，照顧唔熟悉科技嘅市民（例如：長者）。

長官，我認為前線同事嘅角色係：熟悉科技操作、協助市民使用、同時保持人手應變能力。智慧出入境唔係取代人手，而係令人手可以集中處理更複雜嘅個案。
      """,
      ["你覺得邊項科技最值得優先發展？",
       "如果系統故障，點維持服務？",
       "你點樣協助長者使用電子服務？"],
      """
【三層框架】
1. 定義/例子 2. 好處/風險 3. 前線角色：熟悉/協助/應變
      """),

    q("department",
      "你點樣理解入境處嘅「國際合作」角色？",
      """
長官，我理解入境處嘅國際合作主要包括：第一，與其他國家嘅出入境部門交流情報同最佳實踐；第二，參與國際組織（例如：國際民航組織）嘅標準制定；第三，與外國領事館協調簽證同領事保護事宜；第四，與內地及澳門嘅跨境合作（例如：合作查驗）。

長官，我認為國際合作對香港嘅重要性係：第一，香港係國際城市，旅客來自世界各地；第二，跨境犯罪（例如：偽證、人口販運）需要國際合作打擊；第三，香港特區護照嘅免簽安排亦依賴國際關係。

長官，我認為前線同事嘅角色係：準確執行國際合作安排、向外國旅客清楚解釋、同時保持警覺識別跨境風險。
      """,
      ["你覺得入境處可以點加強國際合作？",
       "如果外國政府要求提供資料，你會點處理？",
       "你點樣向外國旅客解釋香港嘅出入境安排？"],
      """
【四層框架】
1. 情報交流 2. 國際組織 3. 領事協調 4. 跨境合作
      """),

    # ========================================================
    # SECTION 5: NATIONAL
    # ========================================================

    q("national",
      "邊個係中聯辦主任？",
      """
長官，據我理解，現任中央人民政府駐香港特別行政區聯絡辦公室主任係周霁。

長官，中聯辦嘅角色係代表中央處理香港事務，促進內地同香港嘅交流合作。
      """,
      ["佢最近有咩公開講話？",
       "中聯辦嘅角色係咩？",
       "你點知呢個資訊？"],
      """
【人物 + 職能框架】
1. 人物：周霁
2. 職能：代表中央處理香港事務
      """),

    q("national",
      "外交部部長係邊個？",
      """
長官，據我理解，現任外交部部長係王毅。

長官，外交部負責中國對外關係同領事保護，對香港嘅國際聯繫亦有重要影響。
      """,
      ["佢最近有咩外訪？",
       "外交部部長同發言人有咩分別？",
       "你點理解中國外交？"],
      """
【人物 + 職能框架】
1. 人物：王毅
2. 職能：對外關係、領事保護
      """),

    q("national",
      "講最近外交部的一次發言。",
      """
長官，我留意到外交部發言人林劍喺 2026 年 12 月 5 日嘅例行記者會上，回應有關打擊跨境電信網絡詐騙嘅問題。發言人表示，中方同緬甸等國積極合作，打擊跨境電信網絡詐騙犯罪，取得顯著成效。

長官，我認為呢次發言反映國際合作對打擊跨境犯罪嘅重要性，入境處喺口岸查驗同情報交流方面亦可配合。
      """,
      ["你覺得點解要打擊跨境詐騙？",
       "入境處可以點配合？",
       "你點向市民解釋？"],
      """
【四層框架】
1. 日期 + 發言人：2026-12-05，林劍
2. 內容：打擊跨境電詐
3. 成效：維護人民財產安全
4. 啟示：國際合作
      """),

    q("national",
      "邊個講架個一次發言？",
      """
長官，該次發言係由外交部發言人林劍主持。

長官，外交部發言人代表外交部回應國際事務，言論以官方公布為準。
      """,
      ["你點確認發言人身份？",
       "發言人嘅角色係咩？",
       "你點確保資訊準確？"],
      """
【人物 + 角色框架】
1. 人物：林劍
2. 角色：代表外交部回應國際事務
      """),

    q("national",
      "維護國家安全領域係咩？揀兩個領域俾指令同事。",
      """
長官，國家安全涵蓋多個領域，包括政治安全、國土安全、軍事安全、經濟安全、文化安全、社會安全、科技安全、網絡安全、生態安全等。

長官，如果我要指令同事，我會揀「網絡安全」同「經濟安全」。網絡安全方面，我會提醒同事注意系統操作安全同資料保密；經濟安全方面，我會提醒同事喺簽證審批時留意涉及敏感行業或技術嘅申請。
      """,
      ["你覺得入境處最相關嘅領域係邊個？",
       "你點指令同事？",
       "你點評估風險？"],
      """
【三層框架】
1. 定義：國家安全涵蓋多領域
2. 兩個例子：網絡安全 + 經濟安全
3. 入境處最相關：政治安全 + 網絡安全
      """),

    q("national",
      "國家安全法對入境工作有咩影響？",
      """
長官，《香港國安法》令入境處工作更強調「國家安全評估」。具體影響包括：嚴格出入境管制、簽證審批更重視風險評估、加強情報分析、深化反恐合作。

長官，我認為前線同事需要理解呢啲影響，喺執行職務時保持警覺，同時按程序辦事，避免過度或不足。
      """,
      ["你覺得最難執行嘅部分係咩？",
       "點平衡便利同安全？",
       "你點向前線同事解釋？"],
      """
【四影響框架】
1. 出入境管制 2. 簽證審批 3. 情報分析 4. 反恐合作
      """),

    q("national",
      "粵港澳大灣區除香港，講6個地方。",
      """
長官，粵港澳大灣區除咗香港，仲包括澳門、廣州、深圳、珠海、佛山、東莞、惠州、中山、江門同肇慶。

長官，如果只講六個內地城市，我會揀廣州、深圳、珠海、佛山、東莞同中山。我認為大灣區合作對入境處嘅通關便利化同人才流動有直接影響。
      """,
      ["你覺得邊個城市同香港最密切？",
       "入境處可以點配合？",
       "你點向市民介紹？"],
      """
【六城市框架】
1. 廣州 2. 深圳 3. 珠海 4. 佛山 5. 東莞 6. 中山
      """),

    q("national",
      "中國的外交政策係點樣？",
      """
長官，中國外交政策以「獨立自主的和平外交」為核心。具體原則包括：尊重主權、反對霸權、推動「人類命運共同體」，並以合作共贏為基本方針。

長官，我認為呢個政策對香港嘅影響係：香港作為國際城市，可以發揮橋樑角色，促進中外交流。
      """,
      ["你點理解「人類命運共同體」？",
       "呢個政策對香港有咩影響？",
       "你點向外國旅客解釋？"],
      """
【三層框架】
1. 核心：獨立自主和平外交
2. 原則：尊重主權、反霸權
3. 對香港：橋樑角色
      """),

    q("national",
      "知唔知155既全寫？",
      """
長官，「155」嘅全寫係「中國共產黨第二十次全國代表大會」。

長官，呢個會議喺 2022 年 10 月舉行，報告內容對國家未來發展有重要指導意義。
      """,
      ["你點理解呢個會議？",
       "同香港有咩關係？",
       "你點確保資訊準確？"],
      """
【全寫 + 意義框架】
1. 全寫：中國共產黨第二十次全國代表大會
2. 時間：2022 年 10 月
      """),

    q("national",
      "155入面講過啲咩野？",
      """
長官，據我理解，「155」報告提出高舉中國特色社會主義偉大旗幟，全面貫徹新時代中國特色社會主義思想，為全面建設社會主義現代化國家、全面推進中華民族偉大復興而團結奮鬥。

長官，報告亦強調高質量發展、科技自立自強、國家安全等方向，對香港嘅發展有重要啟示。
      """,
      ["你覺得對香港有咩啟示？",
       "你點理解「現代化」？",
       "你點向市民解釋？"],
      """
【三層框架】
1. 主題
2. 方向：高質量發展、科技、國安
3. 對香港：科技、金融、綠色
      """),

    q("national",
      "155：關於香港部分？",
      """
長官，「155」報告有關香港嘅部分，主要包括四方面：堅持「一國兩制」、落實國家安全、支持香港發展、保持繁榮穩定。

長官，我認為呢四方面相輔相成：國家安全係基礎，一國兩制係框架，發展同繁榮係目標。
      """,
      ["你覺得最關鍵係邊項？",
       "入境處可以點貢獻？",
       "你點理解「一國兩制」？"],
      """
【四項框架】
1. 一國兩制 2. 國家安全 3. 支持發展 4. 繁榮穩定
      """),

    q("national",
      "有人認為香港同內地越黎越似，你點睇？",
      """
長官，我明白呢個觀察，但我認為要區分「融合」同「同化」。隨住大灣區融合，教育、就業、創科等領域嘅交流加深，生活方式逐步拉近，呢個係自然現象；但香港仍然保留獨立嘅法律制度、出入境管制、貨幣同國際定位。

長官，我認為關鍵係：喺融合過程中保持香港嘅獨特性，同時發揮香港嘅優勢，為國家發展作出貢獻。
      """,
      ["你覺得呢個趨勢好唔好？",
       "有咩風險？",
       "你點向市民解釋？"],
      """
【三層框架】
1. 承認：融合係自然現象
2. 區分：融合 ≠ 同化
3. 價值：一國兩制下嘅獨特性
      """),

    q("national",
      "解釋三層防範機制。",
      """
長官，三層防範機制係香港特區政府為加強反恐能力而設立嘅架構，包含三個層級。最高層係行政長官反恐督導組，負責制定方針策略；第二層係保安局局長反恐統籌組，負責協調各部門合作；第三層係七個跨部門工作小組，負責具體執行反恐措施。

長官，我認為入境處喺第三層工作小組有參與，負責出入境情報同口岸風險識別。
      """,
      ["入境處喺邊一層參與？",
       "你覺得最有效嘅係邊層？",
       "你點向市民解釋？"],
      """
【三層框架】
1. 最高：行政長官督導組
2. 第二：保安局統籌組
3. 第三：七個工作小組
      """),

    q("national",
      "知唔知跨部門反恐專責組？",
      """
長官，我知道。跨部門反恐專責組係香港特區政府於 2018 年成立嘅一個跨紀律部隊平台，專責加強全港嘅反恐能力。成員包括警務處、入境事務處、香港海關、懲教署、消防處同政府飛行服務隊。

長官，我認為呢個平台嘅作用係促進情報交流同聯合演練，提升整體反恐能力。
      """,
      ["佢哋做啲咩？",
       "入境處嘅角色係咩？",
       "你點評價成效？"],
      """
【三層框架】
1. 成立：2018 年
2. 成員：六個紀律部隊
3. 工作：情報交流、聯合演練
      """),

    q("national",
      "跨部門反恐專責組係做啲咩？",
      """
長官，跨部門反恐專責組負責協調各紀律部隊嘅反恐工作。具體工作包括：情報交流、聯合演練、公眾教育。

長官，我認為入境處喺情報交流同口岸風險識別方面可以發揮重要作用。
      """,
      ["入境處喺當中做咩？",
       "你覺得最需要改善嘅係咩？",
       "你點向市民介紹？"],
      """
【三工作框架】
1. 情報交流 2. 聯合演練 3. 公眾教育
      """),

    q("national",
      "入境處近兩三個月除咗打擊非法勞工之外仲有做啲乜？",
      """
長官，據我留意，入境處近兩三個月除咗持續打擊非法勞工，仲有以下工作：進行跨境假結婚犯罪集團聯合行動；推動新型 e-道同大型活動通關安排；與旅遊業監管局採取聯合行動。

長官，我認為呢啲工作反映入境處嘅執法同服務並重，前線同事需要熟悉相關政策同程序。
      """,
      ["你覺得邊項工作最有意義？",
       "跨境假結婚點打擊？",
       "新 e-道有咩好處？"],
      """
【三工作框架】
1. 跨境假結婚聯合行動
2. 新型 e-道 + 大型活動通關
3. 與旅遊業監管局聯合行動
      """),

    q("national",
      "點解要設立一條新打擊非法勞工熱線？",
      """
長官，設立新「打擊非法勞工熱線」主要有三個原因：加強市民參與、提升舉報效率、更有效打擊非法勞工問題。

長官，我認為熱線嘅成效取決於市民信任同保護舉報人機制，前線同事需要確保舉報人資料保密。
      """,
      ["你覺得熱線有用嗎？",
       "點鼓勵市民舉報？",
       "點保護舉報人？"],
      """
【三原因框架】
1. 市民參與 2. 舉報效率 3. 有效打擊
      """),

    q("national",
      "針對非法勞工有咩罰則？",
      """
長官，據我理解，在香港，非法勞工同僱用非法勞工嘅僱主都會面臨嚴厲罰則：非法勞工可被判監及遣返；僱主最高可被判罰款 50 萬港元及監禁 10 年。

長官，我認為罰則嘅阻嚇力取決於執法同宣傳，前線同事需要向僱主清楚解釋法律後果。
      """,
      ["你覺得罰則足夠嗎？",
       "點向僱主宣傳？",
       "你點執行？"],
      """
【兩層罰則框架】
1. 非法勞工：判監 + 遣返
2. 僱主：最高罰款 50 萬 + 監禁 10 年
      """),

    q("national",
      "「十五五」規劃的全稱是什麼？它與香港有什麼關係？",
      """
長官，「十五五」規劃即《中華人民共和國國民經濟和社會發展第十五個五年規劃綱要》，是國家 2026–2030 年的發展藍圖。規劃明確支持香港鞏固國際金融、航運、貿易中心地位，並提出支持香港建設國際創科中心及發展北部都會區。

長官，我認為入境處喺人才流動同口岸便利化方面可以配合十五五規劃，例如優化人才入境計劃審批、推動合作查驗等。
      """,
      ["十五五規劃與十四五規劃最大的分別是什麼？",
       "你認為入境處可以在哪一方面配合十五五規劃？",
       "如果立法會議員問你十五五規劃如何惠及香港市民，你會怎樣回答？"],
      """
【三層框架】
1. 全稱
2. 香港關係：金融、航運、貿易、創科
3. 入境處：人才流動 + 口岸便利化
      """),

    q("national",
      "十五五規劃提出支持香港發展「八大中心」，你能說出其中四項嗎？",
      """
長官，十五五規劃延續十四五方向，支持香港發展「八大中心」。其中四項包括：國際金融中心、國際航運中心、國際貿易中心，以及國際創新科技中心。其餘四項係國際航空樞紐、區域知識產權貿易中心、中外文化藝術交流中心，同亞太區國際法律及爭議解決服務中心。

長官，我認為與入境處工作最相關嘅係國際航空樞紐同國際創科中心，因為涉及人才流動同口岸便利化。
      """,
      ["哪一個中心與入境處的工作最相關？",
       "你認為香港應該優先發展哪一個中心？為什麼？",
       "如果外國商會質疑香港的營商環境，你會怎樣回應？"],
      """
【八大中心框架】
1. 金融 2. 航運 3. 貿易 4. 創科
5. 航空樞紐 6. 知識產權貿易 7. 文化藝術交流 8. 法律及爭議解決
      """),

    q("national",
      "十五五規劃如何處理「粵港澳大灣區」及「北部都會區」的發展？",
      """
長官，十五五規劃繼續強調高質量建設粵港澳大灣區，並支持香港發展北部都會區，與深圳前海、河套等地區深度合作。規劃亦提出便利跨境人員、貨物、資金及數據流動。

長官，我認為入境處喺通關便利化方面可以發揮重要作用，但同時要平衡安全風險。
      """,
      ["北部都會區與入境處的工作有什麼關係？",
       "你認為通關便利化會帶來什麼風險？",
       "如果兩地制度有差異，你認為應該如何處理？"],
      """
【三層框架】
1. 大灣區 2. 北部都會區 3. 入境處：通關便利化
      """),

    q("national",
      "十五五規劃對「人才」有什麼論述？入境處如何配合？",
      """
長官，十五五規劃提出加快建設世界重要人才中心和創新高地，實施更加積極、開放、有效的人才政策。入境處負責執行多項人才入境計劃，例如高才通、優才計劃、非本地畢業生留港安排等。

長官，我認為入境處可以喺審批效率同把關之間取得平衡，確保人才政策有效落實。
      """,
      ["你認為現有的人才計劃有什麼不足？",
       "如果有人在網上批評人才計劃「搶本地人飯碗」，你會怎樣回應？",
       "入境處可以如何在審批人才申請時把關？"],
      """
【三層框架】
1. 國家論述 2. 入境處角色 3. 改善：跨計劃協調
      """),

    q("national",
      "十五五規劃有沒有提及「國家安全」？對入境處有什麼啟示？",
      """
長官，十五五規劃強調統籌發展和安全，提出要堅定維護國家主權、安全、發展利益，並完善國家安全法治體系。對入境處而言，這意味著在出入境管制、簽證審批、情報分析及反恐合作等方面，都要更重視國家安全風險評估。

長官，我認為關鍵係喺便利與安全之間取得平衡，以風險為本進行評估。
      """,
      ["你認為如何在便利與安全之間取得平衡？",
       "如果一位旅客被拒入境後投訴「政治迫害」，你會怎樣回應？",
       "入境處前線同事應如何識別國安風險？"],
      """
【三層框架】
1. 國家論述 2. 入境處 3. 平衡：風險為本
      """),

    q("national",
      "十五五規劃對「綠色發展」及「數字經濟」有什麼著墨？與入境處有什麼關係？",
      """
長官，十五五規劃提出加快發展數字經濟，推動人工智能、大數據、雲計算等與實體經濟深度融合，並強調綠色低碳發展。入境處近年推動電子簽證、e-道、智慧排隊系統等，正是配合數字經濟方向。

長官，我認為電子化要同時考慮系統穩定、資安風險同照顧長者。
      """,
      ["你認為入境處可以如何進一步電子化？",
       "電子化會帶來什麼風險？",
       "如果長者不懂使用電子服務，你會怎樣協助他們？"],
      """
【三層框架】
1. 數字經濟 + 綠色低碳
2. 入境處：電子簽證、e-道
3. 風險：系統故障、資安
      """),

    q("national",
      "十五五規劃提出「高水平對外開放」，對香港及入境處有什麼影響？",
      """
長官，十五五規劃強調穩步擴大制度型開放，推動貿易和投資自由化便利化。香港作為國際城市，會吸引更多外國企業和人才來港。入境處需要優化簽證審批、口岸通關及人才入境安排，以配合國家對外開放的大方向。

長官，我認為前線同事需要熟悉相關政策，並向外國旅客清楚解釋。
      """,
      ["你認為香港應如何吸引更多外國企業？",
       "如果外國記者申請簽證被拒，你會怎樣解釋？",
       "入境處可以如何加強與外國領事館的溝通？"],
      """
【三層框架】
1. 高水平對外開放 2. 香港 3. 入境處：簽證、通關
      """),

    q("national",
      "十五五規劃與「一帶一路」有什麼關係？入境處可以如何參與？",
      """
長官，十五五規劃提出高質量共建「一帶一路」，強調政策溝通、設施聯通、貿易暢通、資金融通、民心相通。香港作為「一帶一路」的重要節點，可以發揮金融、法律、航運等優勢。

長官，我認為入境處可以喺簽證便利方面配合，但同時要評估風險。
      """,
      ["你認為入境處應否為「一帶一路」國家提供簽證便利？",
       "這樣做會有什麼風險？",
       "你會怎樣向市民解釋這些安排？"],
      """
【三層框架】
1. 一帶一路五通 2. 香港 3. 入境處：簽證便利
      """),

    q("national",
      "十五五規劃提出「教育強國」，對香港的教育及人才流動有什麼影響？",
      """
長官，十五五規劃強調加快建設教育強國，推動高等教育高質量發展。香港有多所世界知名大學，可以吸引更多海外及內地學生來港升學。入境處負責處理學生簽證及非本地畢業生留港安排，需要配合教育政策的發展。

長官，我認為前線同事需要熟悉學生簽證要求，並與大學保持溝通。
      """,
      ["你認為香港應否放寬非本地生比例？",
       "如果學生簽證申請人逾期居留，你會怎樣處理？",
       "入境處可以如何與大學合作，確保學生遵守簽證條件？"],
      """
【三層框架】
1. 教育強國 2. 香港 3. 入境處：學生簽證 + IANG
      """),

    q("national",
      "十五五規劃提出「健康中國」，對跨境醫療及人員流動有什麼影響？",
      """
長官，十五五規劃強調全面推進健康中國建設，提升醫療服務水平。隨著大灣區融合，跨境醫療、長者福利等安排會增加兩地人員流動。入境處需要處理相關的簽證、居留及出入境安排。

長官，我認為前線同事需要了解跨境醫療相關政策，並向市民清楚解釋。
      """,
      ["你認為跨境醫療會帶來什麼出入境問題？",
       "如果長期病患者需要頻繁往返兩地，你會怎樣協助？",
       "入境處可以如何與醫務衞生局協調？"],
      """
【三層框架】
1. 健康中國 2. 大灣區 3. 入境處：簽證、居留
      """),

    q("national",
      "你點樣理解「一國兩制」下香港嘅獨特性？",
      """
長官，我理解「一國兩制」下香港嘅獨特性主要體現喺：第一，普通法法律制度；第二，獨立嘅出入境管制；第三，自由開放嘅經濟體系；第四，國際化嘅生活方式同文化。

長官，我認為入境處喺「一國兩制」下嘅角色係：第一，執行香港嘅出入境政策，同時配合國家嘅整體安全考慮；第二，便利人員往來，同時防止危害國家安全嘅人士入境；第三，向國際社會展示香港嘅法治同專業。

長官，我認為關鍵係：唔好將「一國」同「兩制」對立，而係理解兩者相輔相成——國家安全係香港繁榮嘅基礎，香港嘅獨特性亦係國家發展嘅優勢。
      """,
      ["你覺得香港嘅獨特性未來會點變化？",
       "入境處可以點體現「一國兩制」？",
       "如果外國旅客問你香港係咪「同內地一樣」，你會點答？"],
      """
【四獨特 + 入境處角色】
1. 法律 2. 出入境 3. 經濟 4. 文化
      """),

    q("national",
      "你點樣理解「愛國者治港」？對公務員有咩要求？",
      """
長官，我理解「愛國者治港」係指：香港特別行政區嘅管治權必須由愛國者掌握，確保「一國兩制」行穩致遠。

長官，對公務員嘅要求包括：第一，維護國家安全同國家利益；第二，忠誠履行職務；第三，遵守法律同公務員守則；第四，以市民利益為依歸。

長官，我認為入境處作為紀律部隊，前線同事必須理解「愛國者治港」嘅精神，並喺執行職務時體現專業同忠誠。
      """,
      ["你覺得「愛國」同「專業」有冇衝突？",
       "公務員可以對政策提出反對意見嗎？",
       "你點樣向前線同事解釋「愛國者治港」？"],
      """
【三層框架】
1. 定義 2. 對公務員要求 3. 入境處體現
      """),

    # ========================================================
    # SECTION 6: NEWS
    # ========================================================

    q("news",
      "重建後的皇崗口岸採用了什麼新的通關模式？對旅客有什麼好處？",
      """
長官，重建後的皇崗口岸採用「一地兩檢」及「合作查驗、一次放行」模式。已登記的旅客使用自助通道時，只需排隊一次及出示一次證件，便可完成港深兩地出入境手續。整體通關時間由約 30 分鐘縮短至約 5 分鐘。

長官，我認為呢個模式嘅好處係大幅提升通關效率，但前線同事需要熟悉兩地系統同應變安排。
      """,
      ["哪些人士符合資格登記使用「合作查驗」自助通道？",
       "如果旅客沒有登記，可以使用什麼通道？",
       "你覺得這個模式對入境處前線同事的工作有什麼影響？"],
      """
【三層框架】
1. 模式：一地兩檢 + 合作查驗
2. 好處：30 分鐘 → 5 分鐘
3. 影響：前線需熟悉兩地系統
      """,
      published="2026-10-06",
      source="https://www.immd.gov.hk/hkt/press/press-releases/20261006.html"),

    q("news",
      "重建後的皇崗口岸何時正式開通？它的定位是什麼？",
      """
長官，重建後的皇崗口岸於 2026 年 10 月 12 日上午 6 時 30 分正式開通。它的定位是港深之間最重要的 24 小時客運陸路口岸。設計通關流量為每日 20 萬人次。

長官，我認為 24 小時通關對旅客同跨境工作者有實際好處，但同時對前線人手安排同應變能力提出更高要求。
      """,
      ["皇崗口岸與落馬洲口岸在通關模式上有什麼分別？",
       "24 小時通關對旅客有什麼實際好處？",
       "如果口岸人流超出設計容量，你認為可以怎樣應對？"],
      """
【三層框架】
1. 時間：2026-10-12
2. 定位：24 小時
3. 應變：人流超出時
      """,
      published="2026-10-11",
      source="https://www.news.gov.hk/chi/2026/10/20261011/20261011_153039_649.html"),

    q("news",
      "入境處推出了什麼新的流動應用程式？它有什麼用途？",
      """
長官，入境處於 2026 年 9 月 16 日推出「Go香港」流動應用程式，讓合資格的經常訪港旅客可以抵港前用手機申請登記 e-道，提早完成登記手續。

長官，我認為呢個安排方便商務旅客，但旅客使用前仍需核對資格，下載程式唔等於人人可用。
      """,
      ["是否下載了程式就代表人人可以使用 e-道？",
       "旅客使用前需要核對什麼？",
       "你覺得這個安排對經常訪港的商務旅客有什麼幫助？"],
      """
【三層框架】
1. 日期：2026-09-16
2. 用途：抵港前登記 e-道
3. 提醒：下載 ≠ 人人可用
      """,
      published="2026-09-16",
      source="https://www.immd.gov.hk/hks/press/press_releases.html"),

    q("news",
      "2026 年 10 月 30 日公布的 APEC 商務旅遊證安排有什麼變化？",
      """
長官，2026 年 10 月 30 日公布，由 2026 年 11 月 1 日起，已獲香港預先批准的 APEC 商務旅遊證持有人，免簽證留港期限延長至 90 日。

長官，我認為呢個安排有助促進商務往來，但前提係已獲預先批准，前線同事需要核對資格。
      """,
      ["是否所有 APEC 商務旅遊證持卡人都自動適用？",
       "延長逗留期對香港經濟有什麼潛在影響？",
       "你會怎樣向商務旅客解釋這個新安排？"],
      """
【三層框架】
1. 日期：2026-10-30 公布
2. 變化：延長至 90 日
3. 條件：已獲預先批准
      """,
      published="2026-10-30",
      source="https://www.immd.gov.hk/hks/press/press_releases.html"),

    q("news",
      "2026 年香港特區護照新增了哪些免簽證目的地？",
      """
長官，2026 年 7 月 27 日起，香港特區護照持有人可免簽證前往尼加拉瓜及所羅門群島；2026 年 1 月 30 日起可免簽證前往阿塞拜疆。此外，斯里蘭卡於 2026 年 4 月 13 日起給予香港特區護照持有人落地簽證便利。

長官，我認為前線同事需要以官方公布為準，並主動向市民宣傳新安排。
      """,
      ["這些資訊在哪裡可以查證？",
       "免簽安排對市民出遊有什麼實際影響？",
       "你覺得入境處可以怎樣宣傳這些新安排？"],
      """
【三層框架】
1. 2026-07-27：尼加拉瓜、所羅門群島
2. 2026-01-30：阿塞拜疆
3. 2026-04-13：斯里蘭卡落地簽
      """,
      published="2026-07-27",
      source="https://www.immd.gov.hk/hks/press/press_releases.html"),

    q("news",
      "2026 年施政報告宣布延長哪一項與人才留港有關的試行安排？",
      """
長官，2026 年施政報告宣布延長本港大學大灣區校園畢業生納入「留港／回港就業安排」的試行安排，為期兩年。

長官，我認為呢項安排有助吸引大灣區校園畢業生留港發展，入境處負責審批相關申請。
      """,
      ["這項安排適用於哪些畢業生？",
       "你覺得延長安排對香港人才庫有什麼影響？",
       "入境處在這項政策中扮演什麼角色？"],
      """
【三層框架】
1. 政策：延長兩年
2. 對象：大灣區校園畢業生
3. 影響：人才庫 + 入境處審批
      """,
      published="2026-09-16",
      source="https://www.news.gov.hk/eng/2026/09/20260916/20260916_095230_867.html"),

    q("news",
      "2026 年施政報告提出放寬「高才通」哪一方面的續簽要求？",
      """
長官，2026 年施政報告提出放寬初創科企人才在「高才通」下的續簽要求。獲指定公營機構支持的初創科企經營者，可在申請續簽時獲豁免提供公司收入證明等要求。

長官，我認為呢項安排有助支持初創發展，但審批時需要留意濫用風險。
      """,
      ["為什麼初創科企經營者續簽時可能面對困難？",
       "這項放寬安排會不會帶來濫用風險？",
       "你覺得入境處審批續簽時最需要考慮什麼？"],
      """
【三層框架】
1. 政策：放寬初創科企續簽
2. 條件：獲指定公營機構支持
3. 風險：濫用
      """,
      published="2026-09-16",
      source="https://policyaddress.gov.hk/2026/tc/chapter3.html"),

    q("news",
      "2026 年施政報告提出新增什麼簽證類別？目的是什麼？",
      """
長官，2026 年施政報告提出新增簽證類別，容許非本地人士來港參與政府政策局和部門認可的短期培訓課程，助力香港發展為區域培訓中心。

長官，我認為呢項措施有助香港發展培訓產業，但審批時需要確認課程獲認可。
      """,
      ["短期培訓簽證與一般工作簽證有什麼分別？",
       "這項措施對香港有什麼好處？",
       "入境處審批這類申請時需要注意什麼？"],
      """
【三層框架】
1. 政策：短期培訓簽證
2. 目的：區域培訓中心
3. 審批：課程認可
      """,
      published="2026-09-16",
      source="https://policyaddress.gov.hk/2026/tc/chapter3.html"),

    q("news",
      "入境處近月的反非法勞工行動中，其中一次大型行動拘捕了多少人？",
      """
長官，據我留意，例如 2026 年 11 月 9 日的行動拘捕了 25 人；2026 年 6 月 12 日的行動拘捕了 34 人。入境處持續在各區進行反非法勞工行動。

長官，我認為市民舉報對打擊非法勞工非常重要，前線同事需要確保舉報人資料保密。
      """,
      ["非法勞工和僱用非法勞工的僱主分別面對什麼罰則？",
       "入境處如何獲取情報打擊非法勞工？",
       "你覺得市民舉報對打擊非法勞工有多重要？"],
      """
【三層框架】
1. 2026-11-09：25 人
2. 2026-06-12：34 人
3. 市民舉報
      """,
      published="2026-11-09",
      source="https://www.immd.gov.hk/hks/press/press_releases.html"),

    q("news",
      "入境處 2026 年 11 月搗破了什麼類型的犯罪集團？",
      """
長官，入境處於 2026 年 11 月 6 日搗破一個跨境偽證及非法勞工集團。這類集團通常涉及製造或使用虛假證件，並安排非法勞工在港工作。

長官，我認為呢類集團危害身份核實制度，亦可能涉及其他犯罪，需要跨部門合作打擊。
      """,
      ["偽證集團對香港社會有什麼危害？",
       "入境處可以怎樣加強情報收集？",
       "你覺得刑罰是否足夠阻嚇？"],
      """
【三層框架】
1. 2026-11-06：跨境偽證 + 非法勞工
2. 危害：身份核實 + 其他犯罪
3. 應對：情報 + 跨部門
      """,
      published="2026-11-06",
      source="https://www.immd.gov.hk/hks/press/press_releases.html"),

    q("news",
      "入境處與旅遊業監管局採取了什麼聯合行動？",
      """
長官，入境處與旅遊業監管局於 2026 年多次採取聯合行動打擊非法勞工，例如 2026 年 11 月 24 日的行動拘捕一人，10 月 7 日及 9 月 9 日的行動各拘捕兩人。

長官，我認為跨部門合作有助針對行業特性打擊非法勞工，前線同事需要熟悉相關程序。
      """,
      ["為什麼旅遊行業容易出現非法勞工問題？",
       "跨部門合作有什麼好處？",
       "你覺得這類行動應該多久進行一次？"],
      """
【三層框架】
1. 2026-11-24：拘捕 1 人
2. 2026-10-07 / 09-09：各拘捕 2 人
3. 原因：季節性 + 跨部門合作
      """,
      published="2026-11-24",
      source="https://www.immd.gov.hk/hks/press/press_releases.html"),

    q("news",
      "2026 年其中一宗免遣返聲請司法覆核案件中，法庭的取態是什麼？",
      """
長官，2026 年 5 月的一宗案件中，申請人聲稱因欠債被追討而不敢返回原居地。上訴委員會裁定其受傷害程度未達酷刑定義的最低水平。法庭拒絕其司法覆核許可申請，並指出法庭在審理司法覆核時的責任不是重新評估免遣返申請。

長官，我認為呢個裁決反映機制把關同程序公平嘅重要性，前線同事需要準確執行程序。
      """,
      ["免遣返聲請的統一審核機制涵蓋哪些風險？",
       "為什麼法庭不會重新評估申請人的案情？",
       "你覺得這個制度對香港的資源造成什麼壓力？"],
      """
【三層框架】
1. 2026-05：私人債務案件
2. 裁決：未達酷刑標準
3. 啟示：機制把關 + 程序公平
      """,
      published="2026-05-28",
      source="https://v2.hklii.hk/tc/cases/hkcfi/2026/3054"),

]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_bank():
    """Return the full question bank."""
    return BANK


def by_section(section):
    """Return all questions in a given section."""
    return [c for c in BANK if c["section"] == section]


def count_by_section():
    """Return a dict of section -> count."""
    counts = {}
    for c in BANK:
        counts[c["section"]] = counts.get(c["section"], 0) + 1
    return counts



# ============================================================
# DATABASE INITIALIZATION AND MIGRATION
# ============================================================

REPAIR_KEY = "migration_free_trial_repair_v2"


def initialize_database():
    conn = db()

    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        pwd TEXT NOT NULL,
        trial_used INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS orders (
        ref TEXT PRIMARY KEY,
        uid INTEGER NOT NULL REFERENCES users(id),
        amount INTEGER NOT NULL,
        paid INTEGER NOT NULL DEFAULT 0,
        checkout TEXT UNIQUE
    );

    CREATE TABLE IF NOT EXISTS runs (
        uid INTEGER PRIMARY KEY REFERENCES users(id),
        start REAL NOT NULL,
        cards TEXT NOT NULL,
        finished INTEGER NOT NULL DEFAULT 0,
        is_trial INTEGER NOT NULL DEFAULT 0,
        skipped TEXT NOT NULL DEFAULT '[]',
        time_offset REAL NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        follow TEXT NOT NULL DEFAULT '[]',
        framework TEXT NOT NULL DEFAULT '',
        published TEXT NOT NULL DEFAULT '',
        source TEXT NOT NULL DEFAULT '',
        enabled INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER NOT NULL REFERENCES users(id),
        run_start REAL NOT NULL,
        card_idx INTEGER NOT NULL,
        text TEXT NOT NULL DEFAULT '',
        audio_file TEXT NOT NULL DEFAULT '',
        updated REAL NOT NULL,
        score INTEGER,
        comment TEXT NOT NULL DEFAULT '',
        scored_by INTEGER REFERENCES users(id),
        scored_at REAL,
        question_text TEXT NOT NULL DEFAULT ''
    );

    CREATE UNIQUE INDEX IF NOT EXISTS resp_key
    ON responses(uid,run_start,card_idx);

    CREATE TABLE IF NOT EXISTS payment_proofs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER NOT NULL REFERENCES users(id),
        filename TEXT NOT NULL,
        original_name TEXT NOT NULL DEFAULT '',
        mime TEXT NOT NULL DEFAULT '',
        amount INTEGER NOT NULL DEFAULT 0,
        note TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending',
        created REAL NOT NULL,
        reviewed_by INTEGER REFERENCES users(id),
        reviewed_at REAL
    );

    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL DEFAULT ''
    );
    """)

    migrations = {
        "users": {
            "trial_used": "INTEGER NOT NULL DEFAULT 0",
        },
        "runs": {
            "is_trial": "INTEGER NOT NULL DEFAULT 0",
            "skipped": "TEXT NOT NULL DEFAULT '[]'",
            "time_offset": "REAL NOT NULL DEFAULT 0",
        },
        "questions": {
            "framework": "TEXT NOT NULL DEFAULT ''",
            "published": "TEXT NOT NULL DEFAULT ''",
            "source": "TEXT NOT NULL DEFAULT ''",
            "enabled": "INTEGER NOT NULL DEFAULT 1",
        },
        "responses": {
            "score": "INTEGER",
            "comment": "TEXT NOT NULL DEFAULT ''",
            "scored_by": "INTEGER REFERENCES users(id)",
            "scored_at": "REAL",
            "question_text": "TEXT NOT NULL DEFAULT ''",
        },
    }

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        for table, fields in migrations.items():
            columns = {
                row["name"]
                for row in conn.execute(
                    f"PRAGMA table_info({table})"
                )
            }

            for column, definition in fields.items():
                if column not in columns:
                    conn.execute(
                        f"ALTER TABLE {table} "
                        f"ADD COLUMN {column} {definition}"
                    )

        defaults = {
            "payment_instructions":
                "請先由管理員設定轉數快收款資料。",
            "payment_qr": "",
            "demo_video": "",
            "demo_title": "模擬面試示範影片",
            "demo_description":
                "觀看示範，了解模擬面試流程及作答方法。",
        }

        for key, value in defaults.items():
            conn.execute(
                """
                INSERT OR IGNORE INTO settings(key,value)
                VALUES (?,?)
                """,
                (key, value)
            )

       # ====================================================
        # IMPORT ORIGINAL FULL QUESTION BANK
        # ====================================================

        bank_import_key = "full_question_bank_import_v1"

        imported = conn.execute(
            """
            SELECT value
            FROM settings
            WHERE key=?
            """,
            (bank_import_key,)
        ).fetchone()

        if not imported:

            existing_questions = {
                (
                    row["section"],
                    row["question"].strip()
                )
                for row in conn.execute(
                    """
                    SELECT section, question
                    FROM questions
                    """
                ).fetchall()
            }

            added_count = 0

            for c in BANK:

                section = c.get("section", "").strip()
                question = c.get("question", "").strip()
                answer = c.get("answer", "").strip()

                follow = parse_follow(
                    c.get("follow", [])
                )

                framework = c.get("framework", "")
                published = c.get("published", "")
                source = c.get("source", "")

                if section not in SECTIONS:
                    continue

                if not question or not answer:
                    continue

                question_key = (section, question)

                if question_key in existing_questions:
                    continue

                conn.execute(
                    """
                    INSERT INTO questions(
                        section,
                        question,
                        answer,
                        follow,
                        framework,
                        published,
                        source,
                        enabled
                    )
                    VALUES (?,?,?,?,?,?,?,1)
                    """,
                    (
                        section,
                        question,
                        answer,
                        encode(follow),
                        framework,
                        published,
                        source
                    )
                )

                existing_questions.add(question_key)

                added_count += 1

            conn.execute(
                """
                INSERT OR REPLACE INTO settings(key,value)
                VALUES (?,?)
                """,
                (
                    bank_import_key,
                    encode({
                        "completed": datetime.now(HK).isoformat(),
                        "questions_added": added_count
                    })
                )
            )

            print(
                f"[QUESTION BANK] Successfully imported "
                f"{added_count} questions.",
                flush=True
            )

        # Create an administrator on a new installation only
        # when an administrator password has been configured.
        if ADMIN_PASSWORD and not one(
            "SELECT id FROM users WHERE name=?",
            (ADMIN_USER,)
        ):
            if len(ADMIN_PASSWORD) < 12:
                raise RuntimeError(
                    "ADMIN_PASSWORD must be at least 12 characters."
                )

            conn.execute(
                "INSERT INTO users(name,pwd) VALUES (?,?)",
                (
                    ADMIN_USER,
                    generate_password_hash(ADMIN_PASSWORD)
                )
            )

# ============================================================
# EMAIL DATABASE UPGRADE
# ============================================================

def initialize_email_database():
    conn = db()

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        # Existing users initially have no linked email.
        if "email" not in columns:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN email TEXT
                """
            )

        if "email_verified" not in columns:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN email_verified
                INTEGER NOT NULL DEFAULT 0
                """
            )

        if "auth_version" not in columns:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN auth_version
                INTEGER NOT NULL DEFAULT 0
                """
            )

        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_registered_email
            ON users(email COLLATE NOCASE)
            WHERE email IS NOT NULL AND email != ''
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS email_codes (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL,
                purpose TEXT NOT NULL,
                uid INTEGER REFERENCES users(id),
                code_hash TEXT NOT NULL,
                created REAL NOT NULL,
                expires REAL NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                used INTEGER NOT NULL DEFAULT 0
            )
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS
            email_codes_lookup
            ON email_codes(email, purpose, created)
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS email_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                created REAL NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS
            email_requests_lookup
            ON email_requests(email, created)
            """
        )

        # Delete old verification records.
        conn.execute(
            """
            DELETE FROM email_codes
            WHERE expires < ?
            """,
            (time.time() - 86400,)
        )

        conn.execute(
            """
            DELETE FROM email_requests
            WHERE created < ?
            """,
            (time.time() - 86400,)
        )

    print(
        "[EMAIL] Email database initialized.",
        flush=True
    )
def repair_trials_once():
    """
    OPTION B:
    Restore unpaid users who have no interview record
    but were marked as having used their trial.
    """

    if setting(REPAIR_KEY):
        return

    conn = db()

    stamp = datetime.now(HK).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_path = BACKUP_DIR / (
        f"before_trial_repair_{stamp}_{os.getpid()}.sqlite3"
    )

    backup = sqlite3.connect(backup_path)

    try:
        conn.backup(backup)
    finally:
        backup.close()

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        if setting(REPAIR_KEY):
            return

        result = conn.execute(
            """
            UPDATE users
            SET trial_used=0

            WHERE trial_used=1

            AND NOT EXISTS (
                SELECT 1 FROM runs
                WHERE runs.uid=users.id
            )

            AND NOT EXISTS (
                SELECT 1 FROM orders
                WHERE orders.uid=users.id
                AND orders.paid=1 AND orders.product='interview'
            )
            """
        )

        count = result.rowcount

        save_setting(
            REPAIR_KEY,
            encode({
                "completed": datetime.now(HK).isoformat(),
                "restored": count,
                "backup": backup_path.name,
            })
        )

    print(
        f"[FREE TRIAL REPAIR] Restored {count} accounts.",
        flush=True
    )



# ============================================================
# AUTHENTICATION AND PERMISSIONS
# ============================================================

def user():
    uid = session.get("uid")

    if uid is None:
        return None

    row = one(
        """
        SELECT *
        FROM users
        WHERE id=?
        """,
        (uid,)
    )

    if not row:
        session.clear()
        return None

    if session.get("auth_version") != row["auth_version"]:
        session.clear()
        return None

    return row


def login_user(row):
    session.clear()

    session["uid"] = row["id"]

    session["auth_version"] = row["auth_version"]


def require_user():
    u = user()

    if not u:
        abort(401, "請先登入。")

    return u


def is_admin(u):
    return bool(
        u and u["name"] == ADMIN_USER
    )


def require_admin():
    u = require_user()

    if not is_admin(u):
        abort(403, "沒有管理員權限。")

    return u


# ============================================================
# INDEPENDENT PRODUCT ACCESS
# ============================================================







def trial_available(uid):
    row = one(
        "SELECT trial_used FROM users WHERE id=?",
        (uid,)
    )

    return bool(
        row and row["trial_used"] in (0, None)
    )


def get_run(uid):
    return one(
        "SELECT * FROM runs WHERE uid=?",
        (uid,)
    )


def elapsed(run):
    return max(
        0,
        time.time()
        - run["start"]
        + float(run["time_offset"] or 0)
    )


def finished(run):
    return bool(
        run["finished"]
        or elapsed(run) >= TOTAL
    )


def accessible_run():
    u = require_user()
    uid = u["id"]
    run = get_run(uid)

    if not run:
        return u, None

    # A consumed free trial may access its own interview.
    if paid(uid) or run["is_trial"] == 1:
        return u, run

    abort(403, "請購買練習通行證。")


def current_index(cards, passed):
    end = 0

    for index, card in enumerate(cards):
        end += card["seconds"]

        if passed < end:
            return index, end

    return None, end


def active_run():
    u, run = accessible_run()

    if not run or finished(run):
        abort(400, "面試已結束，請返回面試回顧。")

    if request.form.get("run_start") != str(run["start"]):
        abort(400, "面試記錄已更新，請重新整理頁面。")

    cards = json.loads(run["cards"])
    idx, end = current_index(cards, elapsed(run))

    submitted = request.form.get(
        "idx",
        type=int
    )

    if idx is None or idx != submitted:
        abort(400, "此題作答時間已結束。")

    return u, run, cards, idx, end


# ============================================================
# REQUEST PROTECTION
# ============================================================

@app.before_request
def check_requests():
    if request.method != "POST":
        return

    if request.endpoint == "webhook":
        return

    if request.endpoint == "admin_video_save":
        require_admin()

    elif (
        request.content_length is not None
        and request.content_length > FILE_LIMIT + 1024 * 1024
    ):
        abort(413)

    expected = session.get("csrf", "")
    given = request.form.get("csrf", "")

    if not expected or not secrets.compare_digest(
        expected.encode(),
        given.encode()
    ):
        abort(400, "表格已失效，請重新整理頁面。")


@app.after_request
def response_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"

    return response


@app.template_filter("hktime")
def hktime(value):
    try:
        return datetime.fromtimestamp(
            float(value), HK
        ).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OverflowError):
        return "-"


# ============================================================
# WEBSITE DESIGN
# ============================================================

LAYOUT = """
<!doctype html>
<html lang="zh-HK">
<head>
<meta charset="utf-8">
<meta name="viewport"
      content="width=device-width,initial-scale=1">

<title>IO 筆試及面試練習室</title>

<style>
:root{
    --primary:#10665c;
    --dark:#123b38;
    --muted:#617873;
    --border:#d5e4df;
    --bg:#f2f7f5;
}

*{box-sizing:border-box}

body{
    margin:0;
    background:var(--bg);
    color:#193f3b;
    font:17px/1.7 system-ui,sans-serif;
}

main{
    max-width:920px;
    margin:auto;
    padding:20px;
}
/* ==========================================================
   NAVIGATION BAR
   ========================================================== */

nav{
    background:#103f3b;
    color:white;
    padding:14px 22px;
    box-shadow:0 3px 12px #103f3b20;
}

.nav-container{
    max-width:880px;
    margin:auto;
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:15px;
    flex-wrap:wrap;
}

.nav-brand{
    color:white;
    text-decoration:none;
    font-weight:800;
    font-size:20px;
    letter-spacing:.5px;
}

.nav-actions{
    display:flex;
    align-items:center;
    justify-content:flex-end;
    gap:15px;
    flex-wrap:wrap;
}

.nav-username{
    color:#d9eee9;
    font-size:15px;
    font-weight:500;
    overflow-wrap:anywhere;
}

.nav-link{
    color:white;
    text-decoration:none;
    font-weight:600;
    font-size:15px;
}

.nav-link:hover{
    color:#b9f5df;
    text-decoration:underline;
}

.nav-logout-form{
    display:inline-flex;
    align-items:center;
    margin:0;
    padding:0;
}

.nav-logout-button{
    background:#ffffff18;
    color:white;
    border:1px solid #ffffff65;
    padding:7px 16px;
    border-radius:8px;
    font-size:15px;
    font-weight:600;
    margin:0;
    cursor:pointer;
    transition:background .2s;
}

.nav-logout-button:hover{
    background:#b43d3d;
    border-color:#b43d3d;
}

@media(max-width:600px){

    nav{
        padding:12px 15px;
    }

    .nav-container{
        gap:12px;
    }

    .nav-brand{
        font-size:18px;
    }

    .nav-actions{
        gap:12px;
        justify-content:flex-start;
    }

    .nav-username{
        font-size:14px;
    }

    .nav-link{
        font-size:14px;
    }

    .nav-logout-button{
        padding:6px 12px;
        font-size:14px;
    }
}

h1,h2,h3{
    line-height:1.4;
    margin-top:0;
}

a{
    color:var(--primary);
    overflow-wrap:anywhere;
}

article{
    background:white;
    padding:23px;
    border:1px solid var(--border);
    border-radius:16px;
    margin:18px 0;
    box-shadow:0 4px 18px #163c3507;
}

.hero{
    background:linear-gradient(130deg,#103f3b,#16786a);
    color:white;
    padding:30px;
    border-radius:18px;
    margin:15px 0;
}

.hero small{color:#d9eee9}

.hero h1{font-size:30px}

button,.btn{
    background:var(--primary);
    color:white;
    border:0;
    border-radius:9px;
    padding:11px 18px;
    font:inherit;
    cursor:pointer;
    text-decoration:none;
    display:inline-block;
    margin:4px 2px;
}

button:hover,.btn:hover{
    background:#084d45;
}

button:disabled{
    opacity:.5;
    cursor:not-allowed;
}

.danger{background:#a43d3d}
.secondary{background:#506b67}

input,textarea,select{
    border:1px solid #bfd2cc;
    padding:11px;
    border-radius:8px;
    font:inherit;
    max-width:100%;
    background:white;
}

input:not([type=checkbox]):not([type=hidden]),
textarea{
    width:100%;
}

textarea{
    resize:vertical;
}

label{
    display:block;
    margin:12px 0;
}

small{
    color:var(--muted);
}

.notice{
    padding:15px;
    border-radius:10px;
    margin:15px 0;
    background:#e3f5ec;
    color:#166348;
}

.warning{
    background:#fff3d9;
    color:#80570c;
}

.price{
    color:var(--primary);
    font-size:28px;
    font-weight:bold;
}

.grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:14px;
}

.stat{
    background:#e8f3ef;
    border-radius:12px;
    padding:16px;
    text-align:center;
}

.stat strong{
    font-size:24px;
    display:block;
}

video{
    display:block;
    width:100%;
    max-height:530px;
    border-radius:12px;
    background:#102927;
}

audio{
    width:100%;
    margin:10px 0;
}

.video-wrap{
    overflow:hidden;
    border-radius:12px;
    margin:14px 0;
}

.timer{
    position:sticky;
    top:8px;
    z-index:5;
    background:#103f3b;
    color:white;
    padding:15px;
    border-radius:12px;
    display:flex;
    justify-content:space-between;
    gap:10px;
    flex-wrap:wrap;
}

.timer b{
    font-size:21px;
}

details{
    background:#f0f7f4;
    border-radius:10px;
    margin:12px 0;
    padding:12px;
}

summary{
    cursor:pointer;
    font-weight:bold;
}

.pre{
    white-space:pre-wrap;
    overflow-wrap:anywhere;
}

table{
    width:100%;
    border-collapse:collapse;
    font-size:15px;
}

td,th{
    border:1px solid var(--border);
    padding:10px;
    text-align:left;
    vertical-align:top;
}

th{background:#e2f0eb}

.table-wrap{
    overflow-x:auto;
}

.inline{
    display:inline-block;
}

.qr{
    max-width:250px;
    width:100%;
    border-radius:12px;
}

.score{
    color:#14655d;
    font-weight:bold;
    font-size:20px;
}

footer{
    text-align:center;
    margin:35px 0;
    color:#637e77;
    font-size:13px;
}

@media(max-width:600px){
    main{padding:12px}
    article{padding:17px}
    .hero{padding:22px}
    .hero h1{font-size:25px}
    body{font-size:16px}
    h2{font-size:21px}
    .timer{font-size:14px}
}

</style>
</head>

<body>

<nav>
    <div class="nav-container">

        <a href="/" class="nav-brand">
            IO 筆試及面試練習室
        </a>

        {% if viewer %}

            <div class="nav-actions">

                <span class="nav-username">
                    👤 {{ viewer.name }}
                </span>

                <a href="/" class="nav-link">
                    首頁
                </a>

                {% if admin_access %}

                    <a href="/admin" class="nav-link">
                        ⚙️ 管理介面
                    </a>

                {% endif %}

                <form method="post"
                      action="/logout"
                      class="nav-logout-form"
                      onsubmit="return confirm('確定要登出嗎？')">

                    <input type="hidden"
                           name="csrf"
                           value="{{ csrf }}">

                    <button type="submit"
                            class="nav-logout-button">
                        登出
                    </button>

                </form>

            </div>

        {% else %}

            <a href="/" class="nav-link">
                登入 / 免費註冊
            </a>

        {% endif %}

    </div>
</nav>

<main>

{% macro token() %}
<input type="hidden" name="csrf" value="{{ csrf }}">
{% endmacro %}

{% macro action(path,label) %}
<form method="post" action="{{ path }}" class="inline">
    {{ token() }}
    <button>{{ label }}</button>
</form>
{% endmacro %}

{% for message in get_flashed_messages() %}
<div class="notice">{{ message }}</div>
{% endfor %}
"""

# ============================================================
# IO WEBSITE FOOTER — WITH PRIVACY POLICY LINK
# ============================================================

FOOTER = """
<footer style="
    margin-top:40px;
    padding:28px 16px;
    border-top:1px solid #d5e4df;
    text-align:center;
    line-height:1.9;
    overflow-wrap:anywhere;
">

    <div style="
        font-size:19px;
        font-weight:bold;
        color:#10665c;
        margin-bottom:12px;
    ">
        IO 筆試及面試練習室
    </div>

    <!-- CUSTOMER SUPPORT -->

    <div style="
        box-sizing:border-box;
        width:100%;
        max-width:520px;
        background:#e8f3ef;
        border:1px solid #d5e4df;
        border-radius:14px;
        padding:20px;
        margin:15px auto;
    ">

        <div style="
            font-size:17px;
            font-weight:bold;
            color:#103f3b;
            margin-bottom:8px;
        ">
            📧 客戶支援及查詢
        </div>

        <p style="
            font-size:14px;
            color:#506b67;
            margin:8px 0 12px;
        ">
            如有任何帳戶、付款或使用上的問題，
            歡迎透過電郵聯絡我們。
        </p>

        <a href="mailto:admin@dsinterviewroom.com?subject=IO面試練習室查詢"
           style="
               box-sizing:border-box;
               display:inline-block;
               background:#10665c;
               color:white;
               padding:12px 20px;
               border-radius:9px;
               text-decoration:none;
               font-size:16px;
               font-weight:bold;
               overflow-wrap:anywhere;
               max-width:100%;
           ">
            ✉️ admin@dsinterviewroom.com
        </a>

        <p style="
            font-size:13px;
            color:#617873;
            margin:14px 0 0;
        ">
            查詢時請提供你的用戶名稱，
            以便我們盡快跟進。
            請勿提供密碼或電郵驗證碼。
        </p>

        <hr style="
            border:0;
            border-top:1px solid #c9dfd7;
            margin:16px 0;
        ">

        <div style="
            font-size:14px;
            color:#80570c;
        ">
            🕐 轉數快（FPS）付款審核

            <br>

            審核及開通程序可能需時最多
            <strong>24小時（1日）</strong>。

            <br>

            如超過24小時仍未獲開通，
            請透過以上電郵聯絡我們。
        </div>

    </div>

    <!-- PRIVACY POLICY -->

    <div style="
        box-sizing:border-box;
        width:100%;
        max-width:520px;
        margin:22px auto;
        padding:20px;
        background:white;
        border:1px solid #d5e4df;
        border-radius:14px;
    ">

        <div style="
            font-size:17px;
            font-weight:bold;
            color:#103f3b;
            margin-bottom:8px;
        ">
            🔒 私隱及個人資料保障
        </div>

        <p style="
            font-size:14px;
            color:#506b67;
            margin:8px 0 16px;
        ">
            了解我們如何收集、使用、儲存及保護你的個人資料，
            以及如何提出查閱、更正或刪除資料的要求。
        </p>

        <a href="/privacy"
           style="
               box-sizing:border-box;
               display:inline-block;
               max-width:100%;
               background:#10665c;
               color:white;
               padding:12px 22px;
               border-radius:9px;
               text-decoration:underline;
               font-size:16px;
               font-weight:bold;
           ">
            查看私隱政策
        </a>

    </div>

    <!-- COPYRIGHT AND DISCLAIMER -->

    <div style="
        font-size:13px;
        color:#617873;
        margin-top:20px;
    ">

        © 2026 IO 筆試及面試練習室

        <br>

        All Rights Reserved.

        <br><br>

        <a href="/privacy"
           style="
               display:inline-block;
               color:#10665c;
               padding:8px;
               text-decoration:underline;
           ">
            私隱政策 Privacy Policy
        </a>

        <br><br>

        本平台為獨立備試工具，

        <br>

        並非香港入境事務處官方教材，
        亦與香港入境事務處沒有任何隸屬關係。

    </div>

</footer>

</main>
</body>
</html>
"""

def page(template, **values):
    csrf = session.setdefault(
        "csrf",
        secrets.token_urlsafe(32)
    )

    viewer = user()

    return render_template_string(
        LAYOUT + template + FOOTER,
        csrf=csrf,
        viewer=viewer,
        admin_access=is_admin(viewer),
        **values
    )


# ============================================================
# HOMEPAGE
# ============================================================

@app.get("/")
def home():
    u = user()

    run = get_run(u["id"]) if u else None

    unlocked = bool(u and paid(u["id"]))

    trial_left = bool(
        u and not unlocked and trial_available(u["id"])
    )

    trial_run = bool(
        run and run["is_trial"] and not unlocked
    )

    done = bool(run and finished(run))

    minutes = (
        max(0, math.ceil((TOTAL - elapsed(run)) / 60))
        if run else 0
    )

    pending = bool(
        u and one(
            """
            SELECT 1 FROM payment_proofs
            WHERE uid=? AND product='interview' AND status='pending'
            LIMIT 1
            """,
            (u["id"],)
        )
    )

    video = setting("demo_video")

    return page("""
    <section class="hero">
        <h1>入境事務主任模擬面試</h1>

        <p>
            有系統地準備面試，
            練習組織答案及提升臨場表現。
        </p>

        <small>
            自我介紹 · 個人題 · 情景題 · 時事題 ·
            部門題 · 國情題
        </small>
    </section>

    <div class="grid">
        <div class="stat">
            <strong>多於150題</strong>
            完整模擬面試
        </div>

        <div class="stat">
            <strong>28 分鐘</strong>
            限時作答
        </div>

        <div class="stat">
            <strong>6 大範疇</strong>
            全面練習
        </div>
    </div>

    {% if video %}
    <article>
        <h2>▶ {{ video_title }}</h2>

        <div class="video-wrap">
            <video
                controls
                playsinline
                preload="metadata"
                src="/demo-video?v={{ video }}">
                你的瀏覽器不支援影片播放。
            </video>
        </div>

        <p class="pre">{{ video_description }}</p>

        <small>
            觀看示範影片不會扣除免費試用次數。
        </small>
    </article>
    {% endif %}
{% if video %}

    <article>

        <h2>▶ {{ video_title }}</h2>

        <!-- Existing video content -->

        <small>
            觀看示範影片不會扣除免費試用次數。
        </small>

    </article>

    {% endif %}

<!-- =====================================================
         FREE SELF-INTRODUCTION SAMPLE SECTION
         ===================================================== -->

    <article id="self-introduction"
             style="
                padding:0;
                overflow:hidden;
                border:1px solid #c8dfd7;
                box-shadow:0 5px 20px #103f3b10;
             ">

        <!-- HEADER -->

        <div style="
            background:linear-gradient(135deg,#103f3b,#16786a);
            padding:26px 22px;
            color:white;
        ">

            <span style="
                display:inline-block;
                background:#ffffff25;
                border:1px solid #ffffff50;
                color:white;
                padding:5px 14px;
                border-radius:30px;
                font-size:13px;
                font-weight:bold;
                margin-bottom:12px;
            ">
                ⭐ 免費示範 · FREE SAMPLE
            </span>

            <h2 style="
                color:white;
                margin:0 0 10px;
                font-size:25px;
                line-height:1.5;
            ">
                優秀自我介紹示範
            </h2>

            <p style="
                color:#e0f4ed;
                margin:0;
                font-size:16px;
                line-height:1.8;
            ">
                面試的第一印象，由自我介紹開始。
                學習如何透過真實經歷，
                展示你的個人能力、投考動機及適合入境事務主任的特質。
            </p>

        </div>

        <div style="padding:22px;">

            <!-- QUICK INFORMATION -->

            <div class="grid">

                <div class="stat">

                    <strong>3</strong>

                    語言示範

                </div>

                <div class="stat">

                    <strong>2–3 分鐘</strong>

                    建議練習長度

                </div>

                <div class="stat">

                    <strong>4</strong>

                    核心作答部分

                </div>

            </div>

            <!-- INTRODUCTION NOTICE -->

            <div class="notice">

                <strong>
                    💡 自我介紹唔係背履歷
                </strong>

                <p style="margin-bottom:0">

                    一個有說服力的自我介紹，
                    不應只列出學歷及工作經驗，
                    更應透過具體事例，
                    展示你的判斷力、責任感、
                    溝通能力及投考動機。

                </p>

            </div>

            <!-- =================================================
                 SAMPLE CANDIDATE PROFILE
                 ================================================= -->

            <div style="
                border:1px solid #d5e4df;
                border-radius:12px;
                padding:18px;
                margin:18px 0;
                background:#fafdfc;
            ">

                <h3 style="
                    color:#10665c;
                    margin:0 0 12px;
                ">
                    👤 示範考生背景
                </h3>

                <p style="margin:7px 0">
                    <b>姓名：</b>陳俊熙（Jason Chan）
                </p>

                <p style="margin:7px 0">
                    <b>學歷：</b>工商管理學士
                </p>

                <p style="margin:7px 0">
                    <b>工作經驗：</b>兩年銀行客戶服務經驗
                </p>

                <p style="margin:7px 0">
                    <b>個人特質：</b>
                    冷靜、細心、有責任感、具團隊精神
                </p>

                <p style="margin:7px 0">
                    <b>投考職位：</b>入境事務主任
                </p>

                <small>
                    以下人物及經歷均為虛構示範，
                    並非真實考生資料。
                </small>

            </div>

            <!-- =================================================
                 CANTONESE SAMPLE
                 ================================================= -->

            <details style="
                border:1px solid #c9dfd7;
                padding:0;
                overflow:hidden;
                margin:15px 0;
            ">

                <summary style="
                    padding:18px;
                    background:#e3f5ec;
                    color:#10665c;
                    font-size:18px;
                    cursor:pointer;
                ">

                    🇭🇰 廣東話自我介紹示範

                    <br>

                    <small style="
                        font-weight:normal;
                        color:#506b67;
                    ">
                        點擊展開完整示範答案
                    </small>

                </summary>

                <div style="
                    background:white;
                    padding:20px;
                    line-height:2;
                ">

                    <div style="
                        padding:15px;
                        background:#f2f7f5;
                        border-left:4px solid #10665c;
                        border-radius:6px;
                        margin-bottom:20px;
                    ">

                        <b>考官：</b>

                        <br>

                        請你用廣東話介紹一下自己，
                        同埋講下點解你想投考入境事務主任。

                    </div>

                    <h3 style="color:#10665c">
                        🎤 示範答案
                    </h3>

                    <p>

                        各位長官早晨，多謝各位俾我今次面試嘅機會。
                        我叫陳俊熙，畢業於工商管理學系，
                        過去兩年一直喺銀行從事前線客戶服務工作，
                        主要負責處理客戶查詢、核對申請資料，
                        以及協助處理一啲比較複雜嘅個案。

                    </p>

                    <p>

                        如果要用一個工作習慣去形容自己，
                        我會話自己係一個習慣先了解事實，
                        再作判斷嘅人。
                        呢個習慣亦係我考慮投考入境事務主任嘅其中一個原因。

                    </p>

                    <p>

                        我記得有一次，一位客戶因為趕住出外公幹，
                        希望我哋可以即日完成一項銀行服務申請。
                        不過喺核對資料嘅過程中，
                        我發現佢提交嘅文件同系統紀錄有出入。
                        當時客戶情緒比較激動，
                        仲質疑我哋點解唔可以彈性處理。

                    </p>

                    <p>

                        面對呢個情況，
                        我首先耐心聆聽客戶嘅需要，
                        了解佢實際上最急切想解決嘅問題。
                        之後，我重新核對相關紀錄同內部指引，
                        並向主管確認可以採取嘅處理方法。
                        確認之後，我用簡單嘅說話向客戶解釋，
                        點解我哋需要進一步核實資料，
                        同時為佢列出可以接受嘅補充文件，
                        協助佢盡快完成申請。

                    </p>

                    <p>

                        最後，客戶成功喺當日補交所需文件，
                        我哋亦喺符合程序嘅情況下完成申請。
                        呢次經歷令我明白，
                        堅持原則同提供良好服務並唔係互相矛盾。
                        關鍵在於我哋能否喺壓力之下保持冷靜，
                        作出有根據嘅判斷，
                        同時令對方明白我哋嘅決定。

                    </p>

                    <p>

                        除咗前線工作之外，
                        我亦曾經負責協助培訓新同事。
                        我會按照佢哋嘅學習進度，
                        將複雜嘅工作程序拆解成唔同部分，
                        並透過實際個案同定期回饋，
                        協助佢哋逐步建立獨立處理問題嘅能力。
                        呢段經歷令我體會到，
                        領導唔單止係分配工作，
                        更加係了解團隊成員嘅需要，
                        同埋對團隊嘅表現負責。

                    </p>

                    <p>

                        至於點解我選擇投考入境事務主任，
                        係因為我欣賞入境事務處兼具執法同公共服務嘅角色。
                        無論係出入境管制、簽證審批、
                        個人證件服務，定係其他相關工作，
                        都需要同事具備良好嘅判斷力、
                        溝通能力、誠信同責任感。

                    </p>

                    <p>

                        我明白由銀行前線工作轉到紀律部隊，
                        喺工作性質、紀律要求、體能同輪班安排方面，
                        都會面對唔少新挑戰。
                        所以我一直有留意部門嘅工作同最新發展，
                        亦有透過恆常運動、語言練習及模擬面試，
                        為自己做好準備。

                    </p>

                    <p>

                        如果有機會加入入境事務處，
                        我希望將過去累積嘅前線經驗、
                        處理問題嘅能力同團隊合作精神帶入部門，
                        同時保持謙虛學習嘅態度，
                        逐步成為一位能夠獨立判斷、
                        帶領團隊，並且值得市民信任嘅入境事務主任。

                    </p>

                    <p>

                        多謝各位長官。

                    </p>

                    <div class="notice">

                        <strong>
                            ⭐ 值得學習的地方
                        </strong>

                        <ul>

                            <li>
                                開場簡潔，迅速交代個人背景。
                            </li>

                            <li>
                                透過具體工作經歷展示個人能力，
                                而非單純形容自己細心。
                            </li>

                            <li>
                                展示如何平衡程序、公平及服務態度。
                            </li>

                            <li>
                                加入培訓新同事的經歷，
                                展示領導潛質。
                            </li>

                            <li>
                                將個人經驗與入境事務主任的工作要求連繫。
                            </li>

                            <li>
                                主動承認未來挑戰，
                                展示成熟及務實的心態。
                            </li>

                        </ul>

                    </div>

                </div>

            </details>

            <!-- =================================================
                 ENGLISH SAMPLE
                 ================================================= -->

            <details style="
                border:1px solid #c9dfd7;
                padding:0;
                overflow:hidden;
                margin:15px 0;
            ">

                <summary style="
                    background:#e3f5ec;
                    padding:18px;
                    color:#10665c;
                    font-size:18px;
                    cursor:pointer;
                ">

                    🇬🇧 English Self-introduction

                    <br>

                    <small style="
                        font-weight:normal;
                        color:#506b67;
                    ">
                        點擊展開英文自我介紹示範
                    </small>

                </summary>

                <div style="
                    background:white;
                    padding:20px;
                    line-height:1.9;
                ">

                    <div style="
                        padding:15px;
                        background:#f2f7f5;
                        border-left:4px solid #10665c;
                        border-radius:6px;
                    ">

                        <b>Interviewer:</b>

                        <br>

                        Please introduce yourself and explain why
                        you would like to become an Immigration Officer.

                    </div>

                    <h3 style="color:#10665c">
                        🎤 Model Answer
                    </h3>

                    <p>

                        Good morning, members of the interview panel.
                        Thank you for giving me this opportunity
                        to introduce myself.

                    </p>

                    <p>

                        My name is Jason Chan.
                        I graduated with a bachelor's degree in
                        Business Administration and have spent
                        the past two years working in frontline
                        customer service in the banking industry.

                    </p>

                    <p>

                        My responsibilities include handling customer
                        enquiries, verifying application documents
                        and resolving complicated cases.
                        Through these experiences, I have developed
                        a strong sense of responsibility and the
                        ability to make reasoned decisions under pressure.

                    </p>

                    <p>

                        One particular experience has had a significant
                        influence on my decision to pursue a career
                        in the Immigration Department.

                    </p>

                    <p>

                        On one occasion, a customer urgently needed
                        to complete a banking application before
                        travelling overseas.
                        However, I discovered a discrepancy between
                        the documents he submitted and our existing records.
                        The customer became frustrated and requested
                        that I make an exception.

                    </p>

                    <p>

                        Instead of simply rejecting his request,
                        I listened carefully to his concerns,
                        reviewed the relevant procedures and consulted
                        my supervisor about the available options.

                    </p>

                    <p>

                        I then explained the reasons for the verification
                        requirements in plain language and provided
                        him with a clear list of acceptable
                        supporting documents.

                    </p>

                    <p>

                        Eventually, the customer provided the required
                        documents, and we were able to complete
                        the application that day without compromising
                        our procedures.

                    </p>

                    <p>

                        This experience taught me that professionalism
                        involves more than following rules.
                        It also requires sound judgement, empathy
                        and the ability to communicate difficult
                        decisions effectively.

                    </p>

                    <p>

                        In addition, I have assisted in training
                        new colleagues.
                        By adapting my guidance to their individual
                        learning needs, I helped them develop the
                        confidence to handle cases independently.
                        This experience strengthened my interest
                        in leadership and team development.

                    </p>

                    <p>

                        I am particularly attracted to the Immigration
                        Department because its work combines law
                        enforcement with public service.
                        I believe that an Immigration Officer must
                        demonstrate integrity, exercise impartial
                        judgement and lead a team responsibly,
                        while remaining sensitive to the needs
                        of the public.

                    </p>

                    <p>

                        I understand that a career in a disciplined
                        service requires commitment, adaptability
                        and continuous learning.
                        I have been preparing myself through regular
                        physical exercise, language practice and
                        research into the Department's responsibilities.

                    </p>

                    <p>

                        If given the opportunity to join the Department,
                        I hope to build on my frontline experience,
                        develop my leadership abilities and become
                        an officer who serves the community with
                        integrity, professionalism and dedication.

                    </p>

                    <p>

                        Thank you for your time.

                    </p>

                    <div class="notice">

                        <strong>
                            ⭐ 值得學習的英文表達
                        </strong>

                        <p>

                            <b>Sound judgement</b>

                            <br>

                            良好的判斷力

                        </p>

                        <p>

                            <b>Make reasoned decisions under pressure</b>

                            <br>

                            在壓力下作出有理據的決定

                        </p>

                        <p>

                            <b>Without compromising our procedures</b>

                            <br>

                            在不違反既定程序的情況下

                        </p>

                        <p>

                            <b>Exercise impartial judgement</b>

                            <br>

                            作出公平及不偏不倚的判斷

                        </p>

                        <p>

                            <b>Serve the community with integrity</b>

                            <br>

                            以誠信服務社會

                        </p>

                    </div>

                </div>

            </details>

            <!-- =================================================
                 MANDARIN SAMPLE
                 ================================================= -->

            <details style="
                border:1px solid #c9dfd7;
                padding:0;
                overflow:hidden;
                margin:15px 0;
            ">

                <summary style="
                    background:#e3f5ec;
                    padding:18px;
                    color:#10665c;
                    font-size:18px;
                    cursor:pointer;
                ">

                    🇨🇳 普通話自我介紹示範

                    <br>

                    <small style="
                        font-weight:normal;
                        color:#506b67;
                    ">
                        點擊展開普通話完整示範
                    </small>

                </summary>

                <div style="
                    background:white;
                    padding:20px;
                    line-height:2;
                ">

                    <div style="
                        padding:15px;
                        background:#f2f7f5;
                        border-left:4px solid #10665c;
                        border-radius:6px;
                    ">

                        <b>考官：</b>

                        <br>

                        請你用普通話介紹一下自己，
                        並說明你為甚麼希望成為一名入境事務主任。

                    </div>

                    <h3 style="color:#10665c">
                        🎤 示範答案
                    </h3>

                    <p>

                        各位考官，早上好！
                        非常感謝各位給我這次面試的機會。

                    </p>

                    <p>

                        我叫陳俊熙，畢業於工商管理學系。
                        過去兩年，我一直在銀行從事前線客戶服務工作，
                        主要負責處理客戶查詢、核實申請資料，
                        以及協助處理較為複雜的個案。

                    </p>

                    <p>

                        這段工作經歷不但提升了我的溝通能力，
                        也培養了我在壓力下保持冷靜、
                        分析問題及作出判斷的能力。

                    </p>

                    <p>

                        我想分享一次令我印象深刻的工作經歷。

                    </p>

                    <p>

                        有一次，一位客戶因為即將出國公幹，
                        希望我們能夠在當天完成一項銀行服務申請。
                        然而，在核實資料的過程中，
                        我發現他所提交的文件與系統紀錄並不一致。
                        當時，客戶的情緒比較激動，
                        並希望我們能夠作出特別安排。

                    </p>

                    <p>

                        面對這個情況，
                        我首先耐心聆聽客戶的需要，
                        了解他最急切希望解決的問題。
                        隨後，我重新核對相關資料及內部指引，
                        並向主管確認可行的處理方法。

                    </p>

                    <p>

                        在確認相關程序後，
                        我以簡單清晰的語言向客戶解釋核實資料的必要性，
                        同時向他提供可以接受的補充文件清單，
                        協助他盡快完成申請。

                    </p>

                    <p>

                        最終，客戶成功在當天補交所需文件，
                        我們也在符合既定程序的情況下完成了申請。

                    </p>

                    <p>

                        這次經歷令我明白，
                        堅持原則與提供優質服務並不矛盾。
                        關鍵在於能否客觀地分析問題，
                        在壓力下作出合理的判斷，
                        並以適當的方式向對方解釋。

                    </p>

                    <p>

                        除了前線工作以外，
                        我也曾經協助培訓新同事。
                        在指導他們的過程中，
                        我學會了如何根據不同人的學習需要調整教學方式，
                        並透過定期回饋，
                        協助他們逐步建立獨立工作的能力。

                    </p>

                    <p>

                        我希望投考入境事務主任，
                        是因為我認同入境事務處兼具執法與公共服務的角色。
                        我認為這份工作不僅要求人員具備良好的判斷力、
                        誠信及責任感，
                        也需要具備領導能力和團隊合作精神。

                    </p>

                    <p>

                        我明白紀律部隊的工作具有一定的挑戰性，
                        因此，我一直透過體能訓練、語言練習，
                        以及了解部門的工作，
                        為自己做好準備。

                    </p>

                    <p>

                        如果有機會加入入境事務處，
                        我希望能夠充分發揮自己的長處，
                        同時不斷學習和提升自己，
                        成為一名有責任感、具備專業判斷能力，
                        並且值得市民信任的入境事務主任。

                    </p>

                    <p>

                        謝謝各位考官。

                    </p>

                    <div class="notice">

                        <strong>
                            ⭐ 普通話作答技巧
                        </strong>

                        <ul>

                            <li>避免直接將廣東話逐字翻譯。</li>

                            <li>使用自然及完整的普通話句式。</li>

                            <li>保持適當語速及清晰發音。</li>

                            <li>善用「首先、隨後、最終」組織內容。</li>

                            <li>遇到不熟悉的詞語，可改用簡單的表達方式。</li>

                        </ul>

                    </div>

                </div>

            </details>

            <!-- =================================================
                 ANSWER FRAMEWORK
                 ================================================= -->

            <details style="
                margin-top:20px;
                border:1px solid #d5e4df;
            ">

                <summary style="
                    color:#10665c;
                    font-size:18px;
                    padding:5px;
                ">

                    📖 自我介紹黃金四段式框架

                </summary>

                <div style="
                    padding:10px 3px;
                ">

                    <div style="
                        background:white;
                        padding:16px;
                        border-radius:12px;
                        margin:12px 0;
                        border-left:5px solid #10665c;
                    ">

                        <b style="color:#10665c">
                            01｜個人背景
                        </b>

                        <p>
                            建議時間：20–30秒
                        </p>

                        <p>
                            姓名、學歷、工作經驗及
                            最具代表性的個人特質。
                        </p>

                        <small>
                            重點：簡潔直接，
                            不需要逐項背誦履歷。
                        </small>

                    </div>

                    <div style="
                        background:white;
                        padding:16px;
                        border-radius:12px;
                        margin:12px 0;
                        border-left:5px solid #10665c;
                    ">

                        <b style="color:#10665c">
                            02｜具體經歷
                        </b>

                        <p>
                            建議時間：60–75秒
                        </p>

                        <p>
                            選擇一件能夠展示你個人能力的真實經歷，
                            並使用 STAR 框架組織答案。
                        </p>

                        <ul>

                            <li>
                                <b>S – Situation：</b>
                                當時的情況
                            </li>

                            <li>
                                <b>T – Task：</b>
                                你的責任及目標
                            </li>

                            <li>
                                <b>A – Action：</b>
                                你採取的具體行動
                            </li>

                            <li>
                                <b>R – Result：</b>
                                最終結果及反思
                            </li>

                        </ul>

                        <small>
                            重點：考官需要知道你實際做了甚麼，
                            而不只是團隊完成了甚麼。
                        </small>

                    </div>

                    <div style="
                        background:white;
                        padding:16px;
                        border-radius:12px;
                        margin:12px 0;
                        border-left:5px solid #10665c;
                    ">

                        <b style="color:#10665c">
                            03｜投考動機
                        </b>

                        <p>
                            建議時間：30–45秒
                        </p>

                        <p>
                            說明為甚麼選擇入境事務處，
                            以及你的個人能力如何配合職位要求。
                        </p>

                        <small>
                            重點：避免只提及薪酬、
                            福利或工作穩定性。
                        </small>

                    </div>

                    <div style="
                        background:white;
                        padding:16px;
                        border-radius:12px;
                        margin:12px 0;
                        border-left:5px solid #10665c;
                    ">

                        <b style="color:#10665c">
                            04｜準備及展望
                        </b>

                        <p>
                            建議時間：20–30秒
                        </p>

                        <p>
                            交代你為投考所作的準備，
                            並以清晰及具體的職業目標作結。
                        </p>

                        <small>
                            重點：展示你對工作挑戰有合理認識，
                            並願意持續學習。
                        </small>

                    </div>

                </div>

            </details>

            <!-- =================================================
                 COMMON MISTAKES
                 ================================================= -->

            <details style="
                background:#fff8e9;
                border:1px solid #f0dfb5;
                margin-top:15px;
            ">

                <summary style="
                    color:#80570c;
                    font-size:18px;
                    padding:5px;
                ">

                    ⚠️ 自我介紹常見五大失誤

                </summary>

                <div style="padding:10px 5px;">

                    <p>
                        <b>❌ 1. 只列出個人優點</b>
                    </p>

                    <p>
                        「我係一個有責任感、有領導能力、
                        同埋有團隊精神嘅人。」
                    </p>

                    <p style="color:#10665c">
                        ✅ 改善方法：透過一件真實事件，
                        證明自己如何承擔責任及解決問題。
                    </p>

                    <hr style="border:0;border-top:1px solid #e8d5a6;">

                    <p>
                        <b>❌ 2. 投考動機過於空泛</b>
                    </p>

                    <p>
                        「我由細到大都想服務市民。」
                    </p>

                    <p style="color:#10665c">
                        ✅ 改善方法：說明哪一段個人經歷，
                        令你對入境處的工作產生興趣。
                    </p>

                    <hr style="border:0;border-top:1px solid #e8d5a6;">

                    <p>
                        <b>❌ 3. 花太多時間介紹學歷</b>
                    </p>

                    <p style="color:#10665c">
                        ✅ 改善方法：只保留與職位相關的學習、
                        工作或課外活動經驗。
                    </p>

                    <hr style="border:0;border-top:1px solid #e8d5a6;">

                    <p>
                        <b>❌ 4. 完全背誦預先準備的答案</b>
                    </p>

                    <p style="color:#10665c">
                        ✅ 改善方法：記住作答框架及關鍵字，
                        練習以自然方式表達。
                    </p>

                    <hr style="border:0;border-top:1px solid #e8d5a6;">

                    <p>
                        <b>❌ 5. 未能回應延伸追問</b>
                    </p>

                    <p style="color:#10665c">
                        ✅ 改善方法：確保所有經歷均屬真實，
                        並準備解釋自己的行動、決定及反思。
                    </p>

                </div>

            </details>

            <!-- =================================================
                 FOLLOW-UP QUESTIONS
                 ================================================= -->

            <details style="
                margin-top:15px;
                border:1px solid #d5e4df;
            ">

                <summary style="
                    color:#10665c;
                    font-size:18px;
                    padding:5px;
                ">

                    🎯 考官可能提出的延伸追問

                </summary>

                <div style="padding:10px 5px;">

                    <p>
                        完成自我介紹後，
                        嘗試回答以下問題：
                    </p>

                    <ol style="
                        padding-left:25px;
                        line-height:2;
                    ">

                        <li>
                            點解你想放棄銀行工作，
                            轉投紀律部隊？
                        </li>

                        <li>
                            點解你選擇入境處，
                            而唔係其他紀律部隊？
                        </li>

                        <li>
                            你提到自己有領導能力，
                            可唔可以再舉一個例子？
                        </li>

                        <li>
                            如果當時客戶仍然拒絕合作，
                            你會點處理？
                        </li>

                        <li>
                            你認為自己有邊一方面
                            未能符合主任的要求？
                        </li>

                        <li>
                            如果獲派到一個你完全唔熟悉嘅崗位，
                            你會點適應？
                        </li>

                        <li>
                            如果今次投考失敗，
                            你會有咩打算？
                        </li>

                        <li>
                            Why should we select you
                            instead of other candidates?
                        </li>

                        <li>
                            What is the most difficult decision
                            you have ever made?
                        </li>

                        <li>
                            請用普通話說明你如何在壓力下
                            保持良好的工作表現。
                        </li>

                    </ol>

                    <div class="notice">

                        💡 建議每條追問嘗試以30至60秒回答，
                        並透過錄音檢視語速、
                        邏輯及表達方式。

                    </div>

                </div>

            </details>

            <!-- DISCLAIMER -->

            <div style="
                margin-top:20px;
                padding:15px;
                background:#f2f7f5;
                border-radius:10px;
                color:#617873;
                font-size:13px;
                line-height:1.8;
            ">

                <b>📌 使用提示</b>

                <br><br>

                以上內容為模擬面試練習示範，
                並非官方答案或評分準則。

                <br><br>

                建議根據自己的真實背景及經歷修改內容，
                切勿虛構個人經歷或直接背誦示範答案。

                <br><br>

                示範答案提供較完整的內容供學習，
                實際練習時請按語速及指定時間適當刪減。

            </div>

            <!-- =================================================
                 CALL TO ACTION
                 ================================================= -->

            <div style="
                margin-top:22px;
                padding:24px 18px;
                background:linear-gradient(135deg,#103f3b,#16786a);
                border-radius:14px;
                text-align:center;
                color:white;
            ">

                <h3 style="
                    margin:0 0 12px;
                    font-size:21px;
                    color:white;
                ">

                    準備好接受模擬面試挑戰？

                </h3>

                <p style="
                    color:#d9eee9;
                    font-size:15px;
                    margin:12px 0 20px;
                ">

                    從自我介紹到情景題、
                    時事題、部門題及國情題，
                    透過限時練習提升臨場表現。

                </p>

                {% if not u %}

                    <a href="#free-registration"
                       style="
                           background:white;
                           color:#10665c;
                           padding:13px 24px;
                           border-radius:10px;
                           text-decoration:none;
                           display:inline-block;
                           font-weight:bold;
                       ">

                        🎁 立即免費註冊

                    </a>

                    <p style="
                        margin:15px 0 0;
                        font-size:13px;
                        color:#d9eee9;
                    ">

                        免費體驗一次完整模擬面試

                    </p>

                {% elif unlocked %}

                    <p style="
                        margin:0;
                        font-weight:bold;
                    ">

                        ✅ 你已開通無限次模擬面試練習

                    </p>

                {% elif trial_left %}

                    <p style="
                        margin:0;
                        font-weight:bold;
                    ">

                        🎁 你尚有一次免費模擬面試機會

                    </p>

                {% elif pending %}

                    <p style="
                        margin:0;
                        font-weight:bold;
                    ">

                        ⏳ 你的付款證明正在等候審核

                    </p>

                {% else %}

                    <a href="/pay"
                       style="
                           background:white;
                           color:#10665c;
                           padding:13px 24px;
                           border-radius:10px;
                           text-decoration:none;
                           display:inline-block;
                           font-weight:bold;
                       ">

                        🔓 開通無限次練習 HK${{ price }}

                    </a>

                {% endif %}

            </div>

        <div style="
                text-align:center;
                margin-top:15px;
            ">

                <small>

                    ✅ 查看以上示範不會扣除免費試用次數。

                </small>

            </div>

        </div>

    </article>

    {% if not u %}

    <article>

        <h2>🎁 免費試用一次完整模擬面試</h2>

        <p>
            包括限時作答、思考框架、
            追問及參考答案。
        </p>

        <p class="price">
            HK${{ price }}
        </p>

        <p>
            一次付款，無限次重新抽題。
        </p>
    </article>

    <article>
        <h2>登入</h2>

        <form method="post" action="/account">

            {{ token() }}

            <label>
                電郵地址或用戶名稱

                <input
                    type="text"
                    name="name"
                    maxlength="254"
                    autocomplete="username"
                    placeholder="輸入電郵地址或用戶名稱"
                    required>
            </label>

            <label>
                密碼

                <input
                    type="password"
                    name="pwd"
                    maxlength="256"
                    autocomplete="current-password"
                    placeholder="輸入密碼"
                    required>
            </label>

            <button
                type="submit"
                name="op"
                value="login"
                style="width:100%">
                登入
            </button>

        </form>

        <p style="text-align:right">

            <a href="/forgot-password">
                忘記密碼？
            </a>

        </p>
    </article>

    <article>
        <h2>🎁 免費註冊</h2>

        <div class="notice">
            驗證電郵地址後，
            即可免費體驗一次完整模擬面試。
        </div>

        <form method="post" action="/email/request">

            {{ token() }}

            <input
                type="hidden"
                name="purpose"
                value="register">

            <label>
                電郵地址

                <input
                    type="email"
                    name="email"
                    maxlength="254"
                    autocomplete="email"
                    placeholder="example@gmail.com"
                    required>
            </label>

            <button
                type="submit"
                style="width:100%">
                發送電郵驗證碼
            </button>

        </form>

        <p>
            <small>
                系統將發送六位數驗證碼至你的電郵。
                完成驗證後即可設定用戶名稱及密碼。
            </small>
        </p>

       <small>
            電郵地址將用於帳戶驗證、登入及密碼重設，
            並透過第三方電郵服務發送驗證郵件。
        </small>

    </article>

    {% else %}

    <article>
        <h2>歡迎你，{{ u.name }}</h2>
        {% if not admin_access %}

            {% if u.email_verified and u.email %}

                <div class="notice">
                    ✅ 電郵地址已驗證
                    <br>
                    <small>{{ u.email }}</small>
                </div>

            {% else %}

                <div class="notice warning">
                    <b>尚未綁定電郵地址</b>

                    <p>
                        綁定電郵後，你可以使用電郵登入，
                        亦可以在忘記密碼時自行重設。
                    </p>

                    <a href="/link-email" class="btn">
                        📧 立即綁定電郵
                    </a>
                </div>

            {% endif %}

        {% endif %}

        {% if unlocked %}

            <div class="notice">
                ✅ 已開通無限次練習通行證
            </div>

            {% if run %}
                <p>
                    <a href="/practice" class="btn">
                        繼續練習／查看答案
                    </a>
                </p>
            {% endif %}

            <form method="post" action="/start"
                {% if run %}
                onsubmit="return confirm('開始新面試會取代上次練習，確定？')"
                {% endif %}>
                {{ token() }}
                <button>開始新模擬面試</button>
            </form>

        {% elif trial_left %}

            <div class="notice">
                🎁 你尚有一次免費模擬面試機會。
            </div>

            <p>
                開始後將自動計時，
                離開頁面期間亦會繼續計時。
            </p>

            {{ action('/start','▶ 開始免費試用面試') }}

        {% elif trial_run %}

            {% if done %}

                <div class="notice">
                    ✅ 免費模擬面試已完成。
                </div>

                <a class="btn" href="/practice">
                    查看面試回顧及參考答案
                </a>

            {% else %}

                <div class="notice warning">
                    ⏳ 免費面試進行中
                    · 剩餘約 {{ minutes }} 分鐘
                </div>

                <a class="btn" href="/practice">
                    ▶ 繼續免費模擬面試
                </a>

            {% endif %}

        {% else %}

            <div class="notice warning">
                免費試用已使用。
            </div>

        {% endif %}

        {% if not unlocked %}

            <hr>

            {% if pending %}

                <div class="notice">
                    付款證明已提交，等候管理員審核。
                </div>

            {% elif returned %}

                <div class="notice warning">
                    等候付款確認，請稍後重新整理。
                </div>

            {% endif %}

            <h3>升級至無限次練習</h3>

            <p class="price">HK${{ price }}</p>

            <a class="btn" href="/pay">
                購買練習通行證
            </a>

        {% endif %}

        <hr>

        {{ action('/logout','登出') }}

    </article>

    {% endif %}

    <article>
        <h3>練習功能</h3>

        <ul>
            <li>隨機抽取不同面試題目</li>
            <li>每題獨立倒數計時</li>
            <li>思考框架及延伸追問</li>
            <li>文字答案及自願錄音</li>
            <li>完成後查看參考答案</li>
            <li>管理員評分及評語</li>
        </ul>

        <small>
            本平台並非官方教材。
            你主動提交的文字答案及錄音會儲存於伺服器，
            供管理員批改及本人回顧。
        </small>
    </article>

    """,
        u=u,
        run=run,
        unlocked=unlocked,
        trial_left=trial_left,
        trial_run=trial_run,
        done=done,
        minutes=minutes,
        pending=pending,
        returned=request.args.get("returned"),
        price=f"{PRICE / 100:.2f}",
        video=video,
        video_title=setting("demo_title"),
        video_description=setting("demo_description")
    )

# ============================================================
# EMAIL VERIFICATION HELPERS
# ============================================================

EMAIL_PURPOSES = {
    "register": "註冊帳戶",
    "reset": "重設密碼",
    "link": "綁定電郵地址",
}


def normalize_email(raw):
    try:
        result = validate_email(
            (raw or "").strip(),
            check_deliverability=False,
            allow_smtputf8=False
        )

        return result.normalized.casefold()

    except EmailNotValidError:
        abort(400, "請輸入有效的電郵地址。")


def find_email_user(email):
    return one(
        """
        SELECT *
        FROM users
        WHERE email=? COLLATE NOCASE
        AND email_verified=1
        """,
        (email,)
    )


def verification_hash(challenge_id, purpose, email, code):
    message = encode([
        challenge_id,
        purpose,
        email,
        code
    ]).encode("utf-8")

    return hmac.new(
        APP_SECRET.encode("utf-8"),
        message,
        hashlib.sha256
    ).hexdigest()


# ============================================================
# GMAIL API EMAIL SENDING SERVICE
# ============================================================

class GmailServiceError(Exception):

    def __init__(self, reason):

        self.reason = reason

        super().__init__(reason)


# ============================================================
# GOOGLE AUTHENTICATION ERROR DIAGNOSTICS
# ============================================================

def gmail_auth_reason(error):

    allowed_reasons = {

        "invalid_client",
        "invalid_grant",
        "invalid_scope",
        "invalid_request",
        "unauthorized_client",
        "access_denied",
        "deleted_client",
        "temporarily_unavailable",
        "server_error",

    }

    for item in getattr(error, "args", ()):

        if isinstance(item, dict):

            reason = item.get("error")

            if (
                isinstance(reason, str)
                and reason in allowed_reasons
            ):

                return reason

        elif isinstance(item, str):

            reason = item.split(
                ":",
                1
            )[0].strip()

            if reason in allowed_reasons:

                return reason

    return "authentication_failed"


# ============================================================
# GMAIL API HTTP ERROR DIAGNOSTICS
# ============================================================

def gmail_http_reason(response):

    allowed_reasons = {

        "authError",
        "forbidden",
        "insufficientPermissions",
        "accessNotConfigured",
        "domainPolicy",
        "dailyLimitExceeded",
        "userRateLimitExceeded",
        "rateLimitExceeded",
        "backendError",
        "invalidArgument",
        "badRequest",
        "failedPrecondition",
        "quotaExceeded",
        "PERMISSION_DENIED",
        "UNAUTHENTICATED",
        "RESOURCE_EXHAUSTED",
        "INVALID_ARGUMENT",
        "SERVICE_DISABLED",
        "ACCESS_TOKEN_SCOPE_INSUFFICIENT",
        "UNAVAILABLE",

    }

    try:

        data = response.json()

        if not isinstance(data, dict):

            return "unknown"

        error_info = data.get(
            "error",
            {}
        )

        if not isinstance(error_info, dict):

            return "unknown"

        for key in ("errors", "details"):

            items = error_info.get(
                key,
                []
            )

            if not isinstance(items, list):

                continue

            for item in items:

                if not isinstance(item, dict):

                    continue

                reason = item.get("reason")

                if (
                    isinstance(reason, str)
                    and reason in allowed_reasons
                ):

                    return reason

        status = error_info.get("status")

        if (
            isinstance(status, str)
            and status in allowed_reasons
        ):

            return status

    except (
        ValueError,
        TypeError,
        AttributeError
    ):

        pass

    return "unknown"


# ============================================================
# SEND EMAIL THROUGH GMAIL API
# ============================================================

def send_gmail_message(
    recipient,
    subject,
    text_content,
    html_content
):

    if not EMAIL_ENABLED:

        app.logger.error(
            "[GMAIL ERROR] Configuration incomplete."
        )

        raise GmailServiceError(
            "configuration_missing"
        )

    try:

        # Validate recipient email address.

        recipient = validate_email(
            recipient,
            check_deliverability=False,
            allow_smtputf8=False
        ).normalized

        # Create Google OAuth credentials.

        credentials = Credentials(

            token=None,

            refresh_token=GOOGLE_REFRESH_TOKEN,

            token_uri=GMAIL_TOKEN_URI,

            client_id=GOOGLE_CLIENT_ID,

            client_secret=GOOGLE_CLIENT_SECRET,

            scopes=GMAIL_SCOPES,

        )

        # Create the email.

        message = EmailMessage(
            policy=SMTP
        )

        message["From"] = formataddr(
            (
                GMAIL_DISPLAY_NAME,
                GMAIL_SENDER
            )
        )

        message["To"] = recipient

        message["Subject"] = subject

        # Plain text email.

        message.set_content(
            text_content,
            charset="utf-8"
        )

        # HTML email.

        message.add_alternative(
            html_content,
            subtype="html",
            charset="utf-8"
        )

        # Encode the email for Gmail API.

        encoded_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("ascii")

        # Automatically authenticate and send.

        with AuthorizedSession(
            credentials
        ) as client:

            response = client.post(

                GMAIL_SEND_ENDPOINT,

                json={
                    "raw": encoded_message
                },

                timeout=GMAIL_TIMEOUT,

            )

            if not response.ok:

                reason = gmail_http_reason(
                    response
                )

                app.logger.error(
                    "[GMAIL API ERROR] HTTP=%s Reason=%s",
                    response.status_code,
                    reason
                )

                raise GmailServiceError(
                    f"http_{response.status_code}_{reason}"
                )

            try:

                result = response.json()

            except ValueError:

                raise GmailServiceError(
                    "invalid_gmail_response"
                ) from None

            if (
                not isinstance(result, dict)
                or not result.get("id")
            ):

                raise GmailServiceError(
                    "submission_not_confirmed"
                )

        print(
            "[GMAIL SUCCESS] Gmail accepted the email.",
            flush=True
        )

        return True

    except GmailServiceError:

        raise

    except RefreshError as error:

        reason = gmail_auth_reason(
            error
        )

        app.logger.error(
            "[GMAIL AUTH ERROR] Reason=%s",
            reason
        )

        raise GmailServiceError(
            reason
        ) from None

    except requests.exceptions.Timeout:

        app.logger.error(
            "[GMAIL ERROR] Request timed out."
        )

        raise GmailServiceError(
            "timeout"
        ) from None

    except requests.exceptions.ConnectionError:

        app.logger.error(
            "[GMAIL ERROR] Connection failed."
        )

        raise GmailServiceError(
            "connection_failed"
        ) from None

    except TransportError:

        app.logger.error(
            "[GMAIL ERROR] Google transport failure."
        )

        raise GmailServiceError(
            "transport_error"
        ) from None

    except EmailNotValidError:

        app.logger.error(
            "[GMAIL ERROR] Invalid recipient format."
        )

        raise GmailServiceError(
            "invalid_recipient"
        ) from None

    except Exception as error:

        app.logger.error(
            "[GMAIL ERROR] Unexpected error type=%s",
            type(error).__name__
        )

        raise GmailServiceError(
            "unexpected_error"
        ) from None

# ============================================================
# AUTOMATIC ADMIN PAYMENT EMAIL NOTIFICATION
# ============================================================

def send_admin_payment_email(
    uid,
    username,
    customer_email,
    amount,
    payment_method,
    reference,
    notification_type="completed",
    notification_time=None
):

    if not PAYMENT_EMAIL_ENABLED:
        return False

    if not EMAIL_ENABLED or not ADMIN_EMAIL:

        app.logger.error(
            "[PAYMENT EMAIL] Gmail or admin email "
            "is not configured."
        )

        return False

    if notification_type not in (
        "completed",
        "pending"
    ):

        raise ValueError(
            "Invalid payment notification type."
        )

    if notification_time is None:

        notification_time = datetime.now(HK).strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    formatted_amount = f"HK${amount / 100:,.2f}"

    customer_email = (
        customer_email or "未綁定電郵地址"
    )

    # ========================================================
    # PAYMENT STATUS
    # ========================================================

    if notification_type == "pending":

        subject = (
            "【IO 筆試及面試練習室】"
            "🔔 新付款證明待審核 "
            f"{formatted_amount}"
        )

        heading = "🔔 新付款證明待審核"

        status = "等候管理員審核"

        description = (
            "有用戶提交了轉數快付款證明，"
            "請登入管理介面核實實際收款。"
        )

        status_color = "#9a6700"

        status_background = "#fff3d9"

        button_text = "立即審核付款證明"

        dashboard_url = (
            BASE + "/admin/payments"
        )

        reference_label = "付款證明編號"

        amount_label = "應付金額"

        reminder = (
            "付款證明並不代表已成功收款。"
            "請先核實銀行交易紀錄才批准付款。"
        )

    else:

        subject = (
            "【IO 筆試及面試練習室】"
            "✅ 新付款成功 "
            f"{formatted_amount}"
        )

        heading = "✅ 新付款成功"

        status = "付款已確認"

        description = (
            "用戶付款已確認，"
            "無限次模擬面試練習通行證已開通。"
        )

        status_color = "#10665c"

        status_background = "#e3f5ec"

        button_text = "查看管理員控制台"

        dashboard_url = BASE + "/admin"

        reference_label = "訂單編號"

        amount_label = "付款金額"

        reminder = (
            "此訂單已完成付款確認。"
            "你可以登入管理員控制台查看訂單紀錄。"
        )

    # Clearly identify Stripe test payments.

    if payment_method.startswith("Stripe") and not LIVE:

        subject = "[測試付款] " + subject

        heading = "🧪 測試付款成功"

        status = "Stripe 測試模式"

        description = (
            "此為 Stripe 測試付款，"
            "並沒有實際收取款項。"
        )

        reminder = (
            "此通知只供測試用途，"
            "不應計入實際營業收入。"
        )

    # ========================================================
    # PLAIN TEXT EMAIL
    # ========================================================

    text_content = (
        "IO 筆試及面試練習室\n"
        "================================\n\n"

        f"{heading}\n\n"

        "管理員你好！\n\n"

        f"{description}\n\n"

        f"用戶名稱：{username}\n"

        f"用戶 ID：{uid}\n"

        f"註冊電郵：{customer_email}\n"

        f"{amount_label}：{formatted_amount}\n"

        f"付款方式：{payment_method}\n"

        f"付款狀態：{status}\n"

        f"{reference_label}：{reference}\n"

        f"通知時間：{notification_time}（香港時間）\n\n"

        "產品：無限次模擬面試練習通行證\n\n"

        f"{reminder}\n\n"

        f"管理介面：{dashboard_url}\n\n"

        "================================\n"

        "IO 筆試及面試練習室\n"

        "此電郵由系統自動發送。"
    )

    # ========================================================
    # ESCAPE DYNAMIC HTML VALUES
    # ========================================================

    safe_username = escape(str(username))

    safe_uid = escape(str(uid))

    safe_email = escape(str(customer_email))

    safe_reference = escape(str(reference))

    safe_method = escape(str(payment_method))

    safe_time = escape(str(notification_time))

    safe_url = escape(
        dashboard_url,
        quote=True
    )

    # ========================================================
    # PROFESSIONAL HTML PAYMENT EMAIL
    # ========================================================

    html_content = f"""
    <!doctype html>

    <html lang="zh-HK">

    <body style="
        margin:0;
        padding:20px;
        background:#f2f7f5;
        font-family:Arial,sans-serif;
        color:#193f3b;
    ">

        <div style="
            max-width:600px;
            margin:auto;
            background:white;
            border:1px solid #d5e4df;
            border-radius:18px;
            overflow:hidden;
        ">

            <div style="
                background:#103f3b;
                padding:28px;
                text-align:center;
                color:white;
            ">

                <h1 style="
                    margin:0;
                    font-size:26px;
                ">
                    IO 筆試及面試練習室
                </h1>

                <p style="
                    margin:8px 0 0;
                    color:#d9eee9;
                    font-size:15px;
                ">
                    管理員付款通知系統
                </p>

            </div>

            <div style="
                padding:25px;
                line-height:1.8;
            ">

                <div style="
                    background:{status_background};
                    color:{status_color};
                    border-radius:14px;
                    padding:22px;
                    text-align:center;
                ">

                    <h2 style="
                        margin:0 0 10px;
                        font-size:23px;
                    ">
                        {heading}
                    </h2>

                    <div style="
                        font-size:14px;
                        margin-bottom:4px;
                    ">
                        {amount_label}
                    </div>

                    <div style="
                        font-size:36px;
                        font-weight:bold;
                    ">
                        {formatted_amount}
                    </div>

                    <div style="
                        font-size:15px;
                        margin-top:8px;
                        font-weight:bold;
                    ">
                        {status}
                    </div>

                </div>

                <p>管理員你好！</p>

                <p>{description}</p>

                <h3 style="
                    color:#10665c;
                    margin-top:25px;
                ">
                    📋 訂單資料
                </h3>

                <table style="
                    width:100%;
                    border-collapse:collapse;
                    font-size:15px;
                ">

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                            width:32%;
                        ">
                            用戶名稱
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            overflow-wrap:anywhere;
                        ">
                            <b>{safe_username}</b>
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            用戶 ID
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            {safe_uid}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            註冊電郵
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            word-break:break-all;
                        ">
                            {safe_email}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            購買產品
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            無限次模擬面試練習通行證
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            {amount_label}
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            color:#10665c;
                            font-weight:bold;
                        ">
                            {formatted_amount}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            付款方式
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            {safe_method}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            付款狀態
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            color:{status_color};
                            font-weight:bold;
                        ">
                            {status}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            {reference_label}
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            word-break:break-all;
                            font-size:13px;
                        ">
                            {safe_reference}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            background:#edf7f3;
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            通知時間
                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">
                            {safe_time}
                            <br>
                            <small>香港時間（UTC+8）</small>
                        </td>
                    </tr>

                </table>

                <div style="
                    margin-top:22px;
                    padding:15px;
                    background:{status_background};
                    color:{status_color};
                    border-radius:10px;
                    font-size:14px;
                ">

                    {reminder}

                </div>

                <div style="
                    text-align:center;
                    margin:30px 0;
                ">

                    <a href="{safe_url}"
                       style="
                           background:#10665c;
                           color:white;
                           padding:15px 25px;
                           text-decoration:none;
                           border-radius:10px;
                           display:inline-block;
                           font-size:16px;
                           font-weight:bold;
                       ">

                        {button_text} →

                    </a>

                </div>

                <hr style="
                    border:0;
                    border-top:1px solid #d5e4df;
                    margin:25px 0;
                ">

                <div style="
                    text-align:center;
                    color:#617873;
                    font-size:13px;
                    line-height:1.8;
                ">

                    IO 筆試及面試練習室

                    <br>

                    管理員自動付款通知

                    <br>

                    此電郵由系統自動發送

                    <br>

                    請妥善保管用戶及付款資料

                </div>

            </div>

        </div>

    </body>

    </html>
    """

    # ========================================================
    # SEND USING EXISTING GMAIL API
    # ========================================================

    return send_gmail_message(

        recipient=ADMIN_EMAIL,

        subject=subject,

        text_content=text_content,

        html_content=html_content

    )


# ============================================================
# BACKGROUND PAYMENT EMAIL WORKER
# ============================================================

def payment_email_worker(payload):

    try:

        sent = send_admin_payment_email(
            **payload
        )

        if sent:

            app.logger.info(
                "[PAYMENT EMAIL SUCCESS] "
                "UID=%s Type=%s",
                payload["uid"],
                payload["notification_type"]
            )

            print(
                "[PAYMENT EMAIL SUCCESS] "
                "Gmail accepted admin notification.",
                flush=True
            )

        else:

            app.logger.warning(
                "[PAYMENT EMAIL] Notification not sent."
            )

    except GmailServiceError as error:

        app.logger.error(
            "[PAYMENT EMAIL FAILED] "
            "UID=%s Reason=%s",
            payload["uid"],
            error.reason
        )

    except Exception as error:

        app.logger.error(
            "[PAYMENT EMAIL FAILED] "
            "UID=%s Error=%s",
            payload["uid"],
            type(error).__name__
        )


# ============================================================
# QUEUE ADMIN PAYMENT NOTIFICATION
# ============================================================

def notify_admin_payment(
    uid,
    amount,
    payment_method,
    reference,
    notification_type="completed"
):

    if not PAYMENT_EMAIL_ENABLED:
        return False

    if (
        notification_type == "pending"
        and not FPS_UPLOAD_EMAIL_ENABLED
    ):
        return False

    if not EMAIL_ENABLED or not ADMIN_EMAIL:

        app.logger.error(
            "[PAYMENT EMAIL] Email configuration missing."
        )

        return False

    try:

        # Read database information within the Flask request.
        # Do not share SQLite connections with background threads.

        customer = one(
            """
            SELECT
                id,
                name,
                email,
                email_verified
            FROM users
            WHERE id=?
            """,
            (uid,)
        )

        if not customer:

            app.logger.error(
                "[PAYMENT EMAIL] Customer not found. UID=%s",
                uid
            )

            return False

        customer_email = (

            customer["email"]

            if customer["email_verified"]
            and customer["email"]

            else "未綁定電郵地址"

        )
        payload = {
    "uid": uid,
    "username": username,          # 从 users 表取，如 customer["name"]；取不到用 recipient.split("@")[0]
    "recipient": recipient,
    "product": product,
    "amount": int(amount),
    "payment_method": payment_method,
    "reference": str(reference),
    "confirmed_time": datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S"),
    "support_email": get_support_email(),
}

        PAYMENT_EMAIL_EXECUTOR.submit(
            payment_email_worker,
            payload
        )

        print(
            f"[PAYMENT EMAIL] Notification queued. "
            f"UID={uid} Type={notification_type}",
            flush=True
        )

        return True

    except Exception as error:

        app.logger.error(
            "[PAYMENT EMAIL QUEUE FAILED] "
            "UID=%s Error=%s",
            uid,
            type(error).__name__
        )

        # Email failure must not invalidate a payment.

        return False

# ============================================================
# AUTOMATIC SIX-DIGIT VERIFICATION EMAIL
# ============================================================

def send_verification_email(
    email,
    code,
    purpose
):

    if purpose not in EMAIL_PURPOSES:

        raise ValueError(
            "Invalid verification purpose."
        )

    if not re.fullmatch(
        r"[0-9]{6}",
        code
    ):

        raise ValueError(
            "Invalid verification code."
        )

    purpose_label = EMAIL_PURPOSES[purpose]

    expiry_minutes = EMAIL_CODE_EXPIRY // 60

    subject = (
        f"【IO 筆試及面試練習室】"
        f"{purpose_label}驗證碼"
    )

    # ========================================================
    # PLAIN TEXT EMAIL
    # ========================================================

    text_content = (
        "你好！\n\n"
        "多謝使用 IO 筆試及面試練習室。\n\n"
        f"你正在進行：{purpose_label}\n\n"
        f"你的六位數驗證碼為：{code}\n\n"
        f"驗證碼有效時間為{expiry_minutes}分鐘。\n\n"
        "請返回網站並輸入以上驗證碼。\n\n"
        "請勿向任何人提供此驗證碼。\n\n"
        "如果你沒有提出此要求，"
        "請忽略此電郵。\n\n"
        "IO 筆試及面試練習室\n"
        "入境事務主任模擬面試平台"
    )

    # ========================================================
    # PROFESSIONAL HTML EMAIL
    # ========================================================

    html_content = f"""
    <!doctype html>

    <html lang="zh-HK">

    <body style="
        margin:0;
        padding:24px;
        background:#f2f7f5;
        font-family:Arial,sans-serif;
    ">

    <div style="
        max-width:560px;
        margin:auto;
        background:white;
        border-radius:18px;
        overflow:hidden;
        border:1px solid #d5e4df;
    ">

        <div style="
            background:#103f3b;
            color:white;
            padding:28px;
            text-align:center;
        ">

            <h1 style="
                margin:0;
                font-size:25px;
            ">

                IO 筆試及面試練習室

            </h1>

            <p style="
                margin:8px 0 0;
                color:#d9eee9;
            ">

                入境事務主任模擬面試平台

            </p>

        </div>

        <div style="
            padding:28px;
            color:#193f3b;
            line-height:1.8;
        ">

            <h2 style="color:#10665c">

                {purpose_label}

            </h2>

            <p>你好！</p>

            <p>
                多謝使用 IO 筆試及面試練習室。
            </p>

            <p>
                請返回網站並輸入以下六位數驗證碼：
            </p>

            <div style="
                background:#e8f3ef;
                color:#10665c;
                border-radius:14px;
                padding:25px 10px;
                text-align:center;
                font-size:35px;
                font-weight:bold;
                letter-spacing:7px;
            ">

                {code}

            </div>

            <p style="
                text-align:center;
                color:#10665c;
                font-weight:bold;
            ">

                驗證碼將於{expiry_minutes}分鐘後失效

            </p>

            <div style="
                padding:15px;
                background:#fff5df;
                border-radius:10px;
                color:#755515;
                font-size:14px;
            ">

                <b>安全提示</b>

                <br><br>

                請勿向任何人提供此驗證碼，
                包括自稱平台職員的人士。

                <br><br>

                如果你沒有提出此要求，
                請忽略此電郵。

            </div>

            <hr style="
                margin:25px 0;
                border:0;
                border-top:1px solid #d5e4df;
            ">

            <p style="
                color:#617873;
                font-size:13px;
                text-align:center;
            ">

                IO 筆試及面試練習室

                <br>

                此電郵由系統自動發送

                <br>

                請勿直接回覆此電郵

                <br>

                本平台並非入境事務處官方教材

            </p>

        </div>

    </div>

    </body>

    </html>
    """

    return send_gmail_message(

        recipient=email,

        subject=subject,

        text_content=text_content,

        html_content=html_content,

    )


# ============================================================
# CREATE EMAIL VERIFICATION REQUEST
# ============================================================

def create_email_challenge(
    email,
    purpose,
    link_uid=None
):

    if purpose not in EMAIL_PURPOSES:

        abort(
            400,
            "驗證類型不正確。"
        )

    if not EMAIL_ENABLED:

        abort(
            503,
            "電郵服務暫時未能使用，請稍後再試。"
        )

    now = time.time()

    challenge_id = secrets.token_urlsafe(32)

    code = f"{secrets.randbelow(1000000):06d}"

    digest = verification_hash(
        challenge_id,
        purpose,
        email,
        code
    )

    eligible = False

    uid = None

    conn = db()

    # ========================================================
    # VALIDATE REQUEST AND CHECK RATE LIMITS
    # ========================================================

    with conn:

        conn.execute(
            "BEGIN IMMEDIATE"
        )

        conn.execute(
            """
            DELETE FROM email_requests
            WHERE created < ?
            """,
            (now - 86400,)
        )

        conn.execute(
            """
            DELETE FROM email_codes
            WHERE expires < ?
            """,
            (now - 86400,)
        )

        recent = one(
            """
            SELECT
                COUNT(*) AS n,
                MAX(created) AS latest
            FROM email_requests
            WHERE email=?
            AND created>?
            """,
            (
                email,
                now - 3600
            )
        )

        global_count = one(
            """
            SELECT COUNT(*) AS n
            FROM email_requests
            WHERE created>?
            """,
            (now - 3600,)
        )["n"]

        # Check request cooldown.

        if (
            recent["latest"] is not None
            and now - recent["latest"]
            < EMAIL_CODE_COOLDOWN
        ):

            remaining = math.ceil(

                EMAIL_CODE_COOLDOWN
                - (now - recent["latest"])

            )

            abort(
                429,
                f"請等待{remaining}秒後再次要求驗證碼。"
            )

        # Check individual hourly limit.

        if recent["n"] >= EMAIL_HOURLY_LIMIT:

            abort(
                429,
                "驗證碼要求次數過多，請稍後再試。"
            )

        # Check website hourly limit.

        if global_count >= EMAIL_GLOBAL_HOURLY_LIMIT:

            abort(
                429,
                "電郵服務繁忙，請稍後再試。"
            )

        # Record request.

        conn.execute(
            """
            INSERT INTO email_requests(
                email,
                created
            )
            VALUES (?,?)
            """,
            (
                email,
                now
            )
        )

        existing = find_email_user(
            email
        )

        # ====================================================
        # NEW USER REGISTRATION
        # ====================================================

        if purpose == "register":

            eligible = existing is None

        # ====================================================
        # FORGOTTEN PASSWORD
        # ====================================================

        elif purpose == "reset":

            if (
                existing
                and not is_admin(existing)
            ):

                uid = existing["id"]

                eligible = True

        # ====================================================
        # LINK EXISTING ACCOUNT EMAIL
        # ====================================================

        elif purpose == "link":

            current = require_user()

            if (
                current["id"] == link_uid
                and not current["email"]
                and not is_admin(current)
                and existing is None
            ):

                uid = current["id"]

                eligible = True

        # ====================================================
        # CREATE INACTIVE VERIFICATION RECORD
        # ====================================================

        if eligible:

            conn.execute(
                """
                INSERT INTO email_codes(
                    id,
                    email,
                    purpose,
                    uid,
                    code_hash,
                    created,
                    expires,
                    attempts,
                    used
                )
                VALUES (?,?,?,?,?,?,?,0,1)
                """,
                (
                    challenge_id,
                    email,
                    purpose,
                    uid,
                    digest,
                    now,
                    now + EMAIL_CODE_EXPIRY
                )
            )

    # ========================================================
    # SEND AUTOMATIC VERIFICATION EMAIL
    # ========================================================

    # Email is sent outside the database transaction.

    if eligible:

        print(
            f"[EMAIL] Automatic email requested. "
            f"Purpose={purpose}",
            flush=True
        )

        try:

            sent = send_verification_email(
                email,
                code,
                purpose
            )

            if not sent:

                raise GmailServiceError(
                    "submission_not_confirmed"
                )

        except Exception as error:

            reason = (
                error.reason
                if isinstance(
                    error,
                    GmailServiceError
                )
                else type(error).__name__
            )

            app.logger.error(
                "[EMAIL FAILED] Purpose=%s Reason=%s",
                purpose,
                reason
            )

            # Preserve a previously delivered verification
            # code belonging to the same browser, email,
            # operation and account, if still valid.

            previous_id = session.get(
                "email_challenge"
            )

            if previous_id:

                previous = one(
                    """
                    SELECT id
                    FROM email_codes
                    WHERE id=?
                    AND email=?
                    AND purpose=?
                    AND uid IS ?
                    AND used=0
                    AND expires>?
                    AND attempts<?
                    """,
                    (
                        previous_id,
                        email,
                        purpose,
                        uid,
                        time.time(),
                        EMAIL_MAX_ATTEMPTS
                    )
                )

                if previous:

                    challenge_id = previous["id"]

        else:

            # Activate only after Gmail accepts submission.

            with conn:

                conn.execute(
                    "BEGIN IMMEDIATE"
                )

                newer = one(
                    """
                    SELECT 1
                    FROM email_codes
                    WHERE email=?
                    AND purpose=?
                    AND created>?
                    LIMIT 1
                    """,
                    (
                        email,
                        purpose,
                        now
                    )
                )

                if not newer:

                    # Invalidate previously active codes.

                    conn.execute(
                        """
                        UPDATE email_codes
                        SET used=1
                        WHERE email=?
                        AND purpose=?
                        AND used=0
                        """,
                        (
                            email,
                            purpose
                        )
                    )

                    # Activate the new code.

                    conn.execute(
                        """
                        UPDATE email_codes
                        SET used=0
                        WHERE id=?
                        AND expires>?
                        """,
                        (
                            challenge_id,
                            time.time()
                        )
                    )

            print(
                f"[EMAIL SUCCESS] Gmail accepted "
                f"verification email. Purpose={purpose}",
                flush=True
            )

    else:

        print(
            f"[EMAIL SKIPPED] Request not eligible. "
            f"Purpose={purpose}",
            flush=True
        )

    # Never store the six-digit code in the browser.

    session["email_challenge"] = challenge_id

    session["email_purpose"] = purpose

    return challenge_id


# ============================================================
# REQUEST REGISTRATION / RESET / LINK CODE
# ============================================================

@app.post("/email/request")
def request_email_code():

    purpose = request.form.get(
        "purpose",
        ""
    ).strip()

    if purpose not in EMAIL_PURPOSES:

        abort(
            400,
            "操作不正確。"
        )

    email = normalize_email(
        request.form.get(
            "email",
            ""
        )
    )

    link_uid = None

    # ========================================================
    # EXISTING USER EMAIL LINKING
    # ========================================================

    if purpose == "link":

        current = require_user()

        if is_admin(current):

            abort(
                403,
                "管理員帳戶請使用獨立管理設定。"
            )

        if current["email"]:

            abort(
                400,
                "此帳戶已綁定電郵。"
            )

        password = request.form.get(
            "current_password",
            ""
        )

        if not check_password_hash(
            current["pwd"],
            password
        ):

            abort(
                400,
                "目前密碼不正確。"
            )

        link_uid = current["id"]

    elif user():

        abort(
            400,
            "請先登出目前帳戶。"
        )

    # ========================================================
    # AUTOMATIC EMAIL REQUEST
    # ========================================================

    create_email_challenge(
        email,
        purpose,
        link_uid
    )

    # Keep the public message generic to protect account
    # privacy, even when an account is not eligible.

    flash(
        "如電郵地址符合要求，系統會自動發送六位數驗證碼。"
        "請檢查收件箱及垃圾郵件。"
        "如未收到，請等待60秒後再試。"
    )

    return redirect(
        "/email/verify",
        303
    )
# ============================================================
# FORGOT PASSWORD PAGE
# ============================================================

@app.get("/forgot-password")
def forgot_password():
    if user():
        return redirect("/", 303)

    return page("""
    <article>
        <h1>忘記密碼？</h1>

        <p>
            請輸入註冊時使用的電郵地址，
            系統將向符合資格的帳戶發送驗證碼。
        </p>

        <form method="post" action="/email/request">

            {{ token() }}

            <input type="hidden"
                name="purpose"
                value="reset">

            <label>
                已註冊的電郵地址

                <input type="email"
                    name="email"
                    autocomplete="email"
                    maxlength="254"
                    placeholder="example@gmail.com"
                    required>
            </label>

            <button type="submit">
                發送驗證碼
            </button>
        </form>

        <p>
            <a href="/">← 返回登入頁面</a>
        </p>

        <small>
            驗證碼有效時間為10分鐘。
            未綁定電郵的舊帳戶請聯絡管理員。
        </small>
    </article>
    """)


# ============================================================
# VERIFY EMAIL PAGE
# ============================================================

@app.get("/email/verify")
def email_verify():
    purpose = session.get("email_purpose")

    challenge_id = session.get("email_challenge")

    if (
        not challenge_id
        or purpose not in EMAIL_PURPOSES
    ):
        return redirect("/", 303)

    if purpose == "link":
        require_user()

    return page("""
    <article>

        <h1>📧 電郵驗證</h1>

        <h3>{{ purpose_label }}</h3>

        <p>
            請查看電郵信箱，
            並輸入收到的六位數驗證碼。
        </p>

        <div class="notice">
            驗證碼有效時間為10分鐘。
        </div>

        <form method="post"
              action="/email/confirm">

            {{ token() }}

            <label>
                六位數驗證碼

                <input type="text"
                    name="code"
                    inputmode="numeric"
                    autocomplete="one-time-code"
                    pattern="[0-9]{6}"
                    maxlength="6"
                    placeholder="000000"
                    style="
                        font-size:28px;
                        letter-spacing:8px;
                        text-align:center;
                    "
                    required>
            </label>

            {% if purpose == 'register' %}

                <label>
                    用戶名稱

                    <input name="name"
                        minlength="3"
                        maxlength="40"
                        autocomplete="username"
                        required>
                </label>

            {% endif %}

      {% if purpose in ['register','reset'] %}

                <label>

                    {{ '設定密碼' if purpose=='register'
                       else '新密碼' }}

                    <input type="password"
                        name="pwd"
                        minlength="8"
                        maxlength="256"
                        autocomplete="new-password"
                        placeholder="請輸入至少8個字元的密碼"
                        required>

                </label>

                <label>

                    確認密碼

                    <input type="password"
                        name="pwd2"
                        minlength="8"
                        maxlength="256"
                        autocomplete="new-password"
                        placeholder="請再次輸入密碼"
                        required>

                </label>

                <div class="notice"
                     style="
                         font-size:14px;
                         padding:12px 15px;
                         margin:12px 0;
                     ">

                    🔒 <strong>密碼要求</strong>

                    <br>

                    • 密碼至少需要8個字元。

                    <br>

                    • 建議使用英文字母、數字及特殊符號組合。

                    <br>

                    • 兩次輸入的密碼必須一致。

                </div>

            {% endif %}
            <p>
                <button type="submit">
                    {% if purpose=='register' %}
                        驗證並建立帳戶
                    {% elif purpose=='reset' %}
                        驗證並重設密碼
                    {% else %}
                        確認綁定電郵
                    {% endif %}
                </button>
            </p>
        </form>

        <hr>

        <p>沒有收到驗證碼？</p>

        <small>
            請檢查垃圾郵件，
            或等待60秒後重新申請。
        </small>

        {% if purpose=='reset' %}
            <p>
                <a href="/forgot-password">
                    重新申請驗證碼
                </a>
            </p>
        {% elif purpose=='link' %}
            <p>
                <a href="/link-email">
                    重新綁定電郵
                </a>
            </p>
        {% else %}
            <p>
                <a href="/">
                    返回首頁重新申請
                </a>
            </p>
        {% endif %}

    </article>
    """,
        purpose=purpose,
        purpose_label=EMAIL_PURPOSES[purpose]
    )


# ============================================================
# CONFIRM VERIFICATION CODE
# ============================================================

@app.post("/email/confirm")
def confirm_email():
    challenge_id = session.get(
        "email_challenge"
    )

    purpose = session.get(
        "email_purpose"
    )

    if (
        not challenge_id
        or purpose not in EMAIL_PURPOSES
    ):
        abort(400, "驗證要求已失效，請重新申請。")

    code = request.form.get(
        "code", ""
    ).strip()

    if not re.fullmatch(r"[0-9]{6}", code):
        abort(400, "請輸入六位數驗證碼。")

    password = ""
    name = ""

    if purpose in ("register", "reset"):
        password = request.form.get("pwd", "")

        confirm = request.form.get("pwd2", "")

        if not 8 <= len(password) <= 256:
            abort(400, "密碼須為8至256個字元。")

        if password != confirm:
            abort(400, "兩次輸入的密碼不一致。")

    if purpose == "register":
        name = request.form.get(
            "name", ""
        ).strip().casefold()

        if not re.fullmatch(r"[\w.-]{3,40}", name):
            abort(400, "用戶名稱須為3至40個字元。")

        if name == ADMIN_USER:
            abort(409, "此用戶名稱未能使用。")

    if purpose == "link":
        current = require_user()

        if is_admin(current):
            abort(403)

    elif user():
        abort(400, "請先登出目前帳戶。")

    now = time.time()

    success = False
    created_uid = None

    conn = db()

    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            row = one(
                """
                SELECT * FROM email_codes
                WHERE id=?
                AND purpose=?
                """,
                (challenge_id, purpose)
            )

            valid_record = bool(
                row
                and not row["used"]
                and row["expires"] > now
                and row["attempts"] < EMAIL_MAX_ATTEMPTS
            )

            if valid_record:
                expected_hash = verification_hash(
                    challenge_id,
                    purpose,
                    row["email"],
                    code
                )

                correct = hmac.compare_digest(
                    row["code_hash"],
                    expected_hash
                )

                if not correct:
                    conn.execute(
                        """
                        UPDATE email_codes
                        SET attempts=attempts+1,
                            used=CASE
                                WHEN attempts+1 >= ?
                                THEN 1
                                ELSE used
                            END
                        WHERE id=?
                        """,
                        (
                            EMAIL_MAX_ATTEMPTS,
                            challenge_id
                        )
                    )

                else:
                    email = row["email"]

                    if purpose == "register":
                        if (
                            find_email_user(email)
                            or one(
                                """
                                SELECT 1 FROM users
                                WHERE name=?
                                """,
                                (name,)
                            )
                        ):
                            abort(
                                409,
                                "此電郵或用戶名稱未能使用。"
                            )

                        result = conn.execute(
                            """
                            INSERT INTO users(
                                name,pwd,email,
                                email_verified,
                                trial_used,
                                auth_version
                            )
                            VALUES (?,?,?,1,0,0)
                            """,
                            (
                                name,
                                generate_password_hash(password),
                                email
                            )
                        )

                        created_uid = result.lastrowid

                        success = True

                    elif purpose == "reset":
                        account = one(
                            """
                            SELECT * FROM users
                            WHERE id=?
                            AND email=? COLLATE NOCASE
                            AND email_verified=1
                            """,
                            (row["uid"], email)
                        )

                        if account and not is_admin(account):
                            conn.execute(
                                """
                                UPDATE users
                                SET pwd=?,
                                    auth_version=auth_version+1
                                WHERE id=?
                                """,
                                (
                                    generate_password_hash(password),
                                    account["id"]
                                )
                            )

                            success = True

                    elif purpose == "link":
                        if current["id"] != row["uid"]:
                            abort(403, "帳戶不正確。")

                        result = conn.execute(
                            """
                            UPDATE users
                            SET email=?,
                                email_verified=1
                            WHERE id=?
                            AND (email IS NULL OR email='')
                            """,
                            (email, current["id"])
                        )

                        success = result.rowcount == 1

                    if success:
                        # Invalidate all pending codes for
                        # this email after successful verification.
                        conn.execute(
                            """
                            UPDATE email_codes
                            SET used=1
                            WHERE email=?
                            """,
                            (email,)
                        )

    except sqlite3.IntegrityError:
        abort(
            409,
            "此電郵或用戶名稱已被使用。"
        )

    # Handle incorrect codes outside the transaction
    # so the failed attempt is saved.
    if not success:
        flash(
            "驗證碼不正確、已過期或嘗試次數過多。"
            "請檢查後再試或重新申請。"
        )

        return redirect("/email/verify", 303)

    session.pop("email_challenge", None)
    session.pop("email_purpose", None)

    if purpose == "register":
        account = one(
            "SELECT * FROM users WHERE id=?",
            (created_uid,)
        )

        login_user(account)

        flash(
            "電郵驗證成功！"
            "帳戶已建立，你可以開始免費模擬面試。"
        )

    elif purpose == "reset":
        session.clear()

        flash(
            "密碼已成功重設，請使用新密碼登入。"
        )

    elif purpose == "link":
        flash("電郵地址已成功綁定。")

    return redirect("/", 303)


# ============================================================
# EXISTING USERS - LINK EMAIL
# ============================================================

@app.get("/link-email")
def link_email():
    current = require_user()

    if is_admin(current):
        abort(
            403,
            "管理員帳戶不使用公開電郵重設功能。"
        )

    if current["email"]:
        flash("此帳戶已綁定電郵地址。")
        return redirect("/", 303)

    return page("""
    <article>
        <h1>綁定電郵地址</h1>

        <p>
            綁定電郵後，你可以使用電郵登入，
            並在忘記密碼時自行重設。
        </p>

        <form method="post"
              action="/email/request">

            {{ token() }}

            <input type="hidden"
                name="purpose"
                value="link">

            <label>
                電郵地址

                <input type="email"
                    name="email"
                    maxlength="254"
                    autocomplete="email"
                    required>
            </label>

            <label>
                目前帳戶密碼

                <input type="password"
                    name="current_password"
                    maxlength="256"
                    autocomplete="current-password"
                    required>
            </label>

            <button type="submit">
                發送驗證碼
            </button>
        </form>

        <p>
            <a href="/">返回首頁</a>
        </p>
    </article>
    """)
# ============================================================
# LOGIN AND REGISTRATION
# ============================================================
# ============================================================
# LOGIN WITH EMAIL OR USERNAME
# ============================================================

@app.post("/account")
def account():
    identifier = request.form.get(
        "name", ""
    ).strip()

    password = request.form.get(
        "pwd", ""
    )

    operation = request.form.get(
        "op", ""
    )

    if operation != "login":
        abort(
            400,
            "請使用電郵驗證功能註冊新帳戶。"
        )

    if not identifier or not password:
        abort(
            400,
            "請輸入電郵地址或用戶名稱及密碼。"
        )

    if len(identifier) > 254 or len(password) > 256:
        abort(400, "登入資料格式不正確。")

    if "@" in identifier:
        email = normalize_email(identifier)

        row = find_email_user(email)

    else:
        name = identifier.casefold()

        row = one(
            """
            SELECT * FROM users
            WHERE name=?
            """,
            (name,)
        )

    if not row or not check_password_hash(
        row["pwd"],
        password
    ):
        abort(
            401,
            "電郵地址、用戶名稱或密碼不正確。"
        )

    login_user(row)

    return redirect("/", 303)

@app.post("/logout")
def logout():
    session.clear()
    return redirect("/", 303)


# ============================================================
# DEMONSTRATION VIDEO
# ============================================================

@app.get("/demo-video")
def demo_video():
    filename = setting("demo_video")

    if not filename:
        abort(404)

    return send_from_directory(
        VIDEO_DIR,
        filename,
        mimetype="video/mp4",
        conditional=True
    )


@app.get("/admin/video")
def admin_video():
    require_admin()

    return page("""
    <article>
        <h1>示範影片管理</h1>

        <p>
            <a href="/admin">← 返回管理介面</a>
        </p>

        {% if video %}

            <h2>現有示範影片</h2>

            <video controls playsinline
                preload="metadata"
                src="/demo-video?v={{ video }}">
            </video>

        {% else %}

            <div class="notice warning">
                尚未上載示範影片。
            </div>

        {% endif %}

        <form method="post"
              action="/admin/video/save"
              enctype="multipart/form-data">

            {{ token() }}

            <label>
                影片標題
                <input name="title"
                    maxlength="120"
                    value="{{ title }}"
                    required>
            </label>

            <label>
                影片介紹
                <textarea name="description"
                    rows="5"
                    maxlength="2000">{{ description }}</textarea>
            </label>

            <label>
                選擇示範影片（MP4）
                <input type="file"
                    name="video"
                    accept="video/mp4,.mp4"
                    {% if not video %}required{% endif %}>
            </label>

            <small>
                最大100MB。建議使用MP4格式。
                如只修改標題及介紹，毋須重新上載。
            </small>

            <p>
                <button type="submit">
                    儲存示範影片
                </button>
            </p>
        </form>

        {% if video %}

            <form method="post"
                  action="/admin/video/delete"
                  onsubmit="return confirm('確定移除示範影片？')">

                {{ token() }}

                <button class="danger">
                    移除示範影片
                </button>
            </form>

        {% endif %}

        <p>
            <a href="/">查看首頁效果</a>
        </p>
    </article>
    """,
        video=setting("demo_video"),
        title=setting("demo_title"),
        description=setting("demo_description")
    )


@app.post("/admin/video/save")
def admin_video_save():
    require_admin()

    title = request.form.get(
        "title", ""
    ).strip()[:120]

    description = request.form.get(
        "description", ""
    ).strip()[:2000]

    if not title:
        abort(400, "請填寫影片標題。")

    uploaded = request.files.get("video")

    new_filename = None
    new_path = None

    if uploaded and uploaded.filename:
        if Path(uploaded.filename).suffix.lower() != ".mp4":
            abort(400, "只接受MP4影片。")

        header = uploaded.stream.read(32)
        uploaded.stream.seek(0)

        if len(header) < 12 or header[4:8] != b"ftyp":
            abort(400, "未能識別MP4影片格式。")

        new_filename = (
            "demo_" + secrets.token_hex(16) + ".mp4"
        )

        new_path = VIDEO_DIR / new_filename

        try:
            total = 0

            with new_path.open("xb") as output:
                while True:
                    chunk = uploaded.stream.read(1024 * 1024)

                    if not chunk:
                        break

                    total += len(chunk)

                    if total > VIDEO_LIMIT:
                        abort(413)

                    output.write(chunk)

        except Exception:
            new_path.unlink(missing_ok=True)
            raise

    try:
        with db():
            db().execute("BEGIN IMMEDIATE")

            old_filename = setting("demo_video")

            if not new_filename and not old_filename:
                abort(400, "請先選擇示範影片。")

            save_setting("demo_title", title)

            save_setting(
                "demo_description",
                description
            )

            if new_filename:
                save_setting(
                    "demo_video",
                    new_filename
                )

    except Exception:
        if new_path:
            new_path.unlink(missing_ok=True)
        raise

    if new_filename and old_filename:
        try:
            old_path = VIDEO_DIR / Path(old_filename).name
            old_path.unlink(missing_ok=True)
        except OSError:
            app.logger.warning(
                "Unable to remove previous video."
            )

    flash("示範影片已成功更新。")

    return redirect("/admin/video", 303)


@app.post("/admin/video/delete")
def admin_video_delete():
    require_admin()

    with db():
        db().execute("BEGIN IMMEDIATE")
        previous = setting("demo_video")
        save_setting("demo_video", "")

    if previous:
        try:
            (VIDEO_DIR / Path(previous).name).unlink(
                missing_ok=True
            )
        except OSError:
            app.logger.warning(
                "Unable to remove old video file."
            )

    flash("示範影片已移除。")

    return redirect("/admin/video", 303)


# ============================================================
# QUESTION SELECTION
# ============================================================

def draw_interview():
    today = datetime.now(HK).date()

    rows = [
        dict(row)
        for row in all_rows(
            "SELECT * FROM questions WHERE enabled=1"
        )
    ]

    if EXTRA.exists():
        extra = json.loads(
            EXTRA.read_text(encoding="utf-8")
        )

        if not isinstance(extra, list):
            raise ValueError(
                "extra_questions.json must contain a list."
            )

        rows.extend(
            row for row in extra
            if isinstance(row, dict)
            and row.get("enabled", 1)
        )

    chosen = []

    for section, label, count, seconds in PLAN:
        pool = {}

        for row in rows:
            if row.get("section") != section:
                continue

            question = str(
                row.get("question") or ""
            ).strip()

            answer = str(
                row.get("answer") or ""
            ).strip()

            if not question or not answer:
                continue

            if section == "news":
                try:
                    published = date.fromisoformat(
                        row.get("published") or ""
                    )

                except (ValueError, TypeError):
                    continue

                age = (today - published).days

                if not 0 <= age <= 90:
                    continue

                if not str(
                    row.get("source") or ""
                ).startswith("https://"):
                    continue

            pool[question] = row

        if section == "news" and not pool:
            pool["fallback"] = {
                "section": "news",
                "question":
                    "請分享一宗過去九十日內嘅新聞，"
                    "並分析事件同入境工作嘅關係。",
                "answer":
                    "先交代日期、可靠來源及已核實事實，"
                    "再分析對市民及部門工作嘅影響，"
                    "最後提出個人建議。",
                "framework":
                    "日期及來源 → 事實 → 影響 → 建議",
                "follow": [
                    "你點確認新聞內容準確？",
                    "你嘅建議有咩限制？"
                ],
                "published": "",
                "source": ""
            }

        if len(pool) < count:
            raise ValueError(
                f"Not enough questions in {section}"
            )

        selected = random.sample(
            list(pool.values()),
            count
        )

        for row in selected:
            chosen.append({
                **row,
                "label": label,
                "seconds": seconds,
                "follow": parse_follow(
                    row.get("follow")
                ),
                "framework": row.get("framework") or "",
            })

    return chosen


# ============================================================
# START INTERVIEW - FIXED FREE TRIAL
# ============================================================

@app.post("/start")
def start():
    u = require_user()
    uid = u["id"]

    if not paid(uid) and not trial_available(uid):
        previous = get_run(uid)

        if previous and previous["is_trial"] == 1:
            return redirect("/practice", 303)

        return redirect("/pay", 303)

    # Generate questions before consuming a trial.
    try:
        cards = draw_interview()

        if len(cards) != QUESTION_COUNT:
            raise ValueError("Incomplete interview.")

        cards_json = encode(cards)

    except Exception:
        app.logger.exception(
            "Unable to generate interview."
        )

        abort(
            500,
            "未能建立面試，免費試用次數未被扣除。"
        )

    # Trial consumption and interview creation are atomic.
    with db():
        db().execute("BEGIN IMMEDIATE")

        is_trial = 0 if paid(uid) else 1

        if is_trial:
            result = db().execute(
                """
                UPDATE users
                SET trial_used=1
                WHERE id=?
                AND (
                    trial_used=0
                    OR trial_used IS NULL
                )
                """,
                (uid,)
            )

            if result.rowcount != 1:
                previous = get_run(uid)

                if previous and previous["is_trial"]:
                    return redirect("/practice", 303)

                return redirect("/pay", 303)

        db().execute(
            """
            INSERT INTO runs(
                uid,start,cards,finished,
                is_trial,skipped,time_offset
            )
            VALUES (?,?,?,0,?,'[]',0)

            ON CONFLICT(uid) DO UPDATE SET
                start=excluded.start,
                cards=excluded.cards,
                finished=0,
                is_trial=excluded.is_trial,
                skipped='[]',
                time_offset=0
            """,
            (
                uid,
                time.time(),
                cards_json,
                is_trial
            )
        )

    return redirect("/practice", 303)


# ============================================================
# INTERVIEW PAGE
# ============================================================

@app.get("/practice")
def practice():
    u, run = accessible_run()

    if not run:
        return redirect("/", 303)

    cards = json.loads(run["cards"])
    skipped = set(json.loads(run["skipped"] or "[]"))

    answers = {
        row["card_idx"]: dict(row)
        for row in all_rows(
            """
            SELECT * FROM responses
            WHERE uid=? AND run_start=?
            """,
            (u["id"], run["start"])
        )
    }

    passed = elapsed(run)

    if run["finished"] or passed >= TOTAL:
        return page("""
        <h1>面試回顧</h1>

        <article>
            <p>
                已完成本次模擬面試。
                以下參考答案並非官方評分準則。
            </p>
        </article>

        {% for c in cards %}

            {% set idx = loop.index0 %}
            {% set response = answers.get(idx) %}

            <article>
                <small>
                    第 {{ loop.index }} 題 · {{ c.label }}

                    {% if idx in skipped %}
                        · 已跳過
                    {% endif %}
                </small>

                <h2>{{ c.question }}</h2>

                <details>
                    <summary>📖 思考框架</summary>
                    <p class="pre">
                        {{ c.framework or '此題尚未設定框架。' }}
                    </p>
                </details>

                <h3>參考答案</h3>

                <p class="pre">{{ c.answer }}</p>

                {% if c.follow %}
                    <h3>延伸追問</h3>

                    <ul>
                    {% for f in c.follow %}
                        <li>{{ f }}</li>
                    {% endfor %}
                    </ul>
                {% endif %}

                {% if response %}

                    <hr>

                    <h3>你的答案</h3>

                    <p class="pre">{{ response.text }}</p>

                    {% if response.audio_file %}
                        <audio controls
                            src="/audio/{{ response.id }}">
                        </audio>
                    {% endif %}

                    {% if response.score is not none %}
                        <p class="score">
                            管理員評分：
                            {{ response.score }} / 100
                        </p>
                    {% else %}
                        <small>尚未評分</small>
                    {% endif %}

                    {% if response.comment %}
                        <p class="pre">
                            評語：{{ response.comment }}
                        </p>
                    {% endif %}

                {% endif %}

                {% if c.source and c.source.startswith('https://') %}
                    <a href="{{ c.source }}"
                       target="_blank"
                       rel="noopener noreferrer">
                        參考來源 · {{ c.published }}
                    </a>
                {% endif %}
            </article>

        {% endfor %}

        <article>
            {% if unlocked %}
                {{ action('/start','重新抽題') }}
            {% else %}
                <p>免費試用已完成。</p>

                <a class="btn" href="/pay">
                    購買無限次練習通行證
                </a>
            {% endif %}

            <a href="/" class="btn secondary">
                返回首頁
            </a>
        </article>
        """,
            cards=cards,
            answers=answers,
            skipped=skipped,
            unlocked=paid(u["id"])
        )

    idx, end = current_index(cards, passed)

    if idx is None:
        return redirect("/practice", 303)

    card = cards[idx]

    response = answers.get(idx, {})

    return page("""
    <div class="timer">
        <span>
            第 {{ idx + 1 }} / {{ n }} 題
            · {{ card.label }}
        </span>

        <span>
            本題 <b id="slot"></b>
        </span>

        <span>
            全場 <b id="total"></b>
        </span>
    </div>

    <article>
        <small>
            {{ '免費試用' if trial else '已付款練習' }}
        </small>

        <h1>{{ card.question }}</h1>

        <details>
            <summary>📖 睇思考框架</summary>

            <p class="pre">{{ card.framework or '此題尚未設定框架。' }}</p>
        </details>

        <details>
            <summary>展開延伸追問</summary>

            <ul>
                {% for f in card.follow %}
                    <li>{{ f }}</li>
                {% endfor %}
            </ul>
        </details>

        <small>
            時間到會自動轉題。請在倒數結束前儲存答案。
        </small>
    </article>

    <article>
        <h2>你的文字答案</h2>

        <form method="post" action="/response">
            {{ token() }}

            <input type="hidden" name="idx" value="{{ idx }}">
            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <textarea name="text" rows="7"
                maxlength="10000"
                placeholder="輸入你的答案…">{{ response.get('text','') }}</textarea>

            <button>儲存文字答案</button>
        </form>
    </article>

    <article>
        <h2>🎤 錄音作答</h2>

        <p>
            <button type="button" id="record">
                開始錄音
            </button>

            <button type="button"
                    id="stop"
                    class="danger"
                    disabled>
                停止錄音
            </button>
        </p>

        <p id="record-status">
            錄音為自願功能，須允許麥克風權限。
        </p>

        <audio id="preview" controls hidden></audio>

        <form method="post"
              action="/response/audio"
              enctype="multipart/form-data">

            {{ token() }}

            <input type="hidden" name="idx" value="{{ idx }}">

            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <input type="file" name="audio"
                id="audio-file"
                accept="audio/*"
                required>

            <button>上載錄音</button>
        </form>

        <small>
            錄音上限15MB。請於本題結束前完成上載。
        </small>

        {% if response.get('audio_file') %}

            <p>已儲存錄音：</p>

            <audio controls
                src="/audio/{{ response.id }}">
            </audio>

        {% endif %}
    </article>

    <article>
        <form method="post"
              action="/skip"
              class="inline">

            {{ token() }}

            <input type="hidden" name="idx" value="{{ idx }}">

            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <button class="secondary">
                跳過此題
            </button>
        </form>

        <form method="post"
              action="/finish"
              class="inline"
              onsubmit="return confirm('確定提早結束面試並查看答案？')">

            {{ token() }}

            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <button class="danger">
                提早結束面試
            </button>
        </form>
    </article>

    <script>
    const started = Date.now();
    const slotSeconds = {{ left }};
    const totalSeconds = {{ remaining }};

    let submitting = false;

    document.querySelectorAll('form').forEach(form=>{
        form.addEventListener('submit',event=>{
            if(!event.defaultPrevented){
                submitting = true;
            }
        });
    });

    function formatSeconds(n){
        n = Math.max(0,n);

        return Math.floor(n/60)
            + ':'
            + String(n%60).padStart(2,'0');
    }

    function tick(){
        const passed = Math.floor(
            (Date.now()-started)/1000
        );

        const left = slotSeconds-passed;

        document.getElementById('slot').textContent =
            formatSeconds(left);

        document.getElementById('total').textContent =
            formatSeconds(totalSeconds-passed);

        if(left <= 15){
            document.getElementById('slot').style.color =
                '#ffcb80';
        }

        if(left <= 0 && !submitting){
            window.location.reload();
        }
    }

    tick();

    setInterval(tick,500);

    const recordButton = document.getElementById('record');
    const stopButton = document.getElementById('stop');
    const audioInput = document.getElementById('audio-file');
    const preview = document.getElementById('preview');
    const status = document.getElementById('record-status');

    let recorder;
    let stream;
    let chunks = [];
    let previewUrl;

    if(!navigator.mediaDevices || !window.MediaRecorder){
        recordButton.disabled = true;

        status.textContent =
            '此瀏覽器不支援即時錄音，可以直接選擇音訊檔案。';
    }

    recordButton.addEventListener('click', async ()=>{
        recordButton.disabled = true;

        try{
            stream = await navigator.mediaDevices.getUserMedia({
                audio:true
            });

            chunks = [];

            recorder = new MediaRecorder(stream);

            recorder.ondataavailable = event=>{
                if(event.data.size){
                    chunks.push(event.data);
                }
            };

            recorder.onstop = ()=>{
                stream.getTracks().forEach(t=>t.stop());

                const type = recorder.mimeType || 'audio/webm';

                const blob = new Blob(chunks,{type});

                if(previewUrl){
                    URL.revokeObjectURL(previewUrl);
                }

                previewUrl = URL.createObjectURL(blob);

                preview.src = previewUrl;
                preview.hidden = false;

                const extension =
                    type.includes('mp4') ? 'm4a' :
                    type.includes('ogg') ? 'ogg' : 'webm';

                try{
                    const file = new File(
                        [blob],
                        'recording.'+extension,
                        {type}
                    );

                    const transfer = new DataTransfer();

                    transfer.items.add(file);

                    audioInput.files = transfer.files;

                    status.textContent =
                        '錄音完成，請按「上載錄音」儲存。';

                }catch(error){
                    status.textContent =
                        '未能自動選取錄音，請使用手動上載。';
                }

                recordButton.disabled = false;
                stopButton.disabled = true;
            };

            recorder.start();

            stopButton.disabled = false;

            status.textContent = '🔴 錄音中…';

        }catch(error){
            if(stream){
                stream.getTracks().forEach(t=>t.stop());
            }

            recordButton.disabled = false;

            status.textContent =
                '未能啟用麥克風，請檢查瀏覽器權限。';
        }
    });

    stopButton.addEventListener('click',()=>{
        if(recorder && recorder.state==='recording'){
            stopButton.disabled = true;
            recorder.stop();
        }
    });

    window.addEventListener('pagehide',()=>{
        if(stream){
            stream.getTracks().forEach(t=>t.stop());
        }
    });
    </script>
    """,
        card=card,
        response=response,
        idx=idx,
        n=len(cards),
        run=run,
        trial=bool(run["is_trial"]),
        left=math.ceil(end - passed),
        remaining=math.ceil(TOTAL - passed)
    )


# ============================================================
# SAVE ANSWERS
# ============================================================

@app.post("/response")
def save_text():
    with db():
        db().execute("BEGIN IMMEDIATE")

        u, run, cards, idx, end = active_run()

        text = request.form.get(
            "text", ""
        ).strip()[:10000]

        db().execute(
            """
            INSERT INTO responses(
                uid,run_start,card_idx,
                text,updated,question_text
            )
            VALUES (?,?,?,?,?,?)

            ON CONFLICT(uid,run_start,card_idx)
            DO UPDATE SET
                text=excluded.text,
                updated=excluded.updated,
                question_text=excluded.question_text
            """,
            (
                u["id"],
                run["start"],
                idx,
                text,
                time.time(),
                cards[idx]["question"]
            )
        )

    flash("文字答案已儲存。")

    return redirect("/practice", 303)


def save_upload(upload, folder, allowed):
    if not upload or not upload.filename:
        abort(400, "請選擇檔案。")

    mime = (upload.mimetype or "").split(";")[0].lower()

    if mime not in allowed:
        abort(400, "不支援此檔案格式。")

    data = upload.stream.read(FILE_LIMIT + 1)

    if not data:
        abort(400, "檔案沒有內容。")

    if len(data) > FILE_LIMIT:
        abort(413)

    if mime == "image/png" and not data.startswith(
        b"\x89PNG\r\n\x1a\n"
    ):
        abort(400, "PNG圖片格式不正確。")

    if mime == "image/jpeg" and not data.startswith(
        b"\xff\xd8\xff"
    ):
        abort(400, "JPEG圖片格式不正確。")

    if mime == "application/pdf" and not data.startswith(
        b"%PDF-"
    ):
        abort(400, "PDF檔案格式不正確。")

    folder.mkdir(parents=True, exist_ok=True)

    filename = (
        secrets.token_hex(20)
        + "."
        + allowed[mime]
    )

    (folder / filename).write_bytes(data)

    return filename, mime


@app.post("/response/audio")
def save_audio():
    u, run, cards, idx, end = active_run()

    folder = AUDIO_DIR / str(u["id"])

    filename, mime = save_upload(
        request.files.get("audio"),
        folder,
        {
            "audio/webm": "webm",
            "audio/ogg": "ogg",
            "audio/mp4": "m4a",
            "audio/x-m4a": "m4a",
            "audio/mpeg": "mp3",
            "audio/wav": "wav",
            "audio/x-wav": "wav",
        }
    )

    try:
        with db():
            db().execute("BEGIN IMMEDIATE")

            u, run, cards, idx, end = active_run()

            db().execute(
                """
                INSERT INTO responses(
                    uid,run_start,card_idx,
                    audio_file,updated,question_text
                )
                VALUES (?,?,?,?,?,?)

                ON CONFLICT(uid,run_start,card_idx)
                DO UPDATE SET
                    audio_file=excluded.audio_file,
                    updated=excluded.updated,
                    question_text=excluded.question_text
                """,
                (
                    u["id"],
                    run["start"],
                    idx,
                    filename,
                    time.time(),
                    cards[idx]["question"]
                )
            )

    except Exception:
        (folder / filename).unlink(missing_ok=True)
        raise

    flash("錄音已成功上載。")

    return redirect("/practice", 303)


@app.get("/audio/<int:rid>")
def play_audio(rid):
    u = require_user()

    row = one(
        "SELECT * FROM responses WHERE id=?",
        (rid,)
    )

    if not row or not row["audio_file"]:
        abort(404)

    if row["uid"] != u["id"] and not is_admin(u):
        abort(403)

    return send_from_directory(
        AUDIO_DIR / str(row["uid"]),
        row["audio_file"],
        conditional=True
    )


# ============================================================
# SKIP AND FINISH
# ============================================================

@app.post("/skip")
def skip():
    with db():
        db().execute("BEGIN IMMEDIATE")

        u, run, cards, idx, end = active_run()

        skipped = set(
            json.loads(run["skipped"] or "[]")
        )

        skipped.add(idx)

        # Never modify run.start.
        # Saved responses remain associated with this interview.
        new_offset = max(
            float(run["time_offset"] or 0),
            end - (time.time() - run["start"])
        )

        db().execute(
            """
            UPDATE runs
            SET skipped=?,
                time_offset=?,
                finished=?
            WHERE uid=? AND start=?
            """,
            (
                encode(sorted(skipped)),
                new_offset,
                int(idx == len(cards) - 1),
                u["id"],
                run["start"]
            )
        )

    return redirect("/practice", 303)


@app.post("/finish")
def finish():
    u, run = accessible_run()

    if not run:
        return redirect("/", 303)

    if request.form.get("run_start") != str(run["start"]):
        abort(400, "面試記錄已更新。")

    with db():
        db().execute(
            """
            UPDATE runs
            SET finished=1
            WHERE uid=? AND start=?
            """,
            (u["id"], run["start"])
        )

    return redirect("/practice", 303)


V4_PRICING_TEMPLATE = """
{% if u %}

<article style="
    padding:25px;
    text-align:center;
">

    <h2>選擇你的備試套裝</h2>

    <div class="grid">

        <div style="
            background:#e8f1ff;
            padding:22px;
            border-radius:14px;
        ">

            <h3 style="color:#285ea8">

                📝 模擬筆試

            </h3>

            <div style="
                font-size:32px;
                font-weight:bold;
                color:#285ea8;
            ">

                HK$200

            </div>

            <p>

                10份試卷
                <br>
                180條選擇題
                <br>
                4篇中英文寫作

            </p>

            <a href="/pay/written"
               class="btn"
               style="background:#285ea8">

                筆試套裝

            </a>

        </div>

        <div style="
            background:#e3f5ec;
            padding:22px;
            border-radius:14px;
        ">

            <h3 style="color:#10665c">

                🎤 模擬面試

            </h3>

            <div style="
                font-size:32px;
                font-weight:bold;
                color:#10665c;
            ">

                HK$450

            </div>

            <p>

                六大面試範疇
                <br>
                28分鐘限時練習
                <br>
                無限次重新抽題

            </p>

            <a href="/pay/interview"
               class="btn">

                面試套裝

            </a>

        </div>

    </div>

    <p style="margin-top:22px">

        <a href="/shop"
           class="btn secondary">

            查看我的產品及購買紀錄

        </a>

    </p>

</article>

{% endif %}

"""

# ============================================================
# ADMIN DASHBOARD
# ============================================================
# ============================================================
# ADMIN GMAIL CONNECTION TEST
# ============================================================

@app.post("/admin/test-email")
def admin_test_email():
    require_admin()

    if not EMAIL_ENABLED:
        flash(
            "Gmail API設定未完成，"
            "請檢查Render環境變數。"
        )

        return redirect("/admin", 303)

    now = time.time()

    with db():
        db().execute("BEGIN IMMEDIATE")

        last_test = float(
            setting("last_gmail_test", "0")
        )

        if now - last_test < 60:
            flash("請等待60秒後再次測試。")

            return redirect("/admin", 303)

        save_setting(
            "last_gmail_test",
            str(now)
        )

    try:
        send_gmail_message(
            recipient=GMAIL_SENDER,

            subject="【IO 筆試及面試練習室】Gmail API連接測試",

            text_content=(
                "Gmail API測試郵件。\n\n"
                "如你收到此電郵，代表平台已成功"
                "透過Gmail API提交測試郵件。"
            ),

            html_content="""
            <div style="
                background:#edf7f3;
                padding:30px;
                border-radius:15px;
                font-family:Arial,sans-serif;
            ">

                <h2 style="color:#10665c">
                    IO 筆試及面試練習室
                </h2>

                <h3>✅ Gmail API 測試成功</h3>

                <p>
                    你已收到平台發出的測試郵件。
                </p>

                <p>
                    下一步可以測試新用戶註冊及密碼重設。
                </p>

            </div>
            """
        )

        flash(
            "✅ Gmail已接受測試郵件，"
            "請檢查你的收件箱及垃圾郵件。"
        )

    except Exception as error:
        app.logger.error(
            "Gmail test failed. Error type: %s",
            type(error).__name__
        )

        flash(
            "❌ Gmail發送失敗。"
            "請檢查API設定及Google授權狀態。"
        )

    return redirect("/admin", 303)
@app.get("/admin")
def admin():
    require_admin()

    rows = all_rows(
        """
        SELECT * FROM users ORDER BY id
        """
    )

    users = []

    for row in rows:
        run = get_run(row["id"])

        if paid(row["id"]):
            status = "已付款"

        elif trial_available(row["id"]):
            status = "免費試用未使用"

        elif run and run["is_trial"]:
            status = (
                "免費試用已完成"
                if finished(run)
                else "免費試用進行中"
            )

        else:
            status = "免費試用已使用"

        users.append({
            "id": row["id"],
            "name": row["name"],
            "status": status
        })

    orders = all_rows(
        """
        SELECT * FROM orders
        ORDER BY rowid DESC LIMIT 100
        """
    )

    question_count = one(
        "SELECT COUNT(*) AS n FROM questions"
    )["n"]

    pending_count = one(
        """
        SELECT COUNT(*) AS n
        FROM payment_proofs
        WHERE status='pending'
        """
    )["n"]

    return page("""
    <h1>管理員控制台</h1>

    <div class="grid">
        <div class="stat">
            <strong>{{ users|length }}</strong>
            註冊用戶
        </div>

        <div class="stat">
            <strong>{{ question_count }}</strong>
            題庫數量
        </div>

        <div class="stat">
            <strong>{{ pending_count }}</strong>
            待審核付款
        </div>
    </div>
<article>

        <h2>📧 電郵服務管理</h2>

        <p>
            電郵服務供應商：Google Gmail API
        </p>

        <div class="notice">
            支援新用戶註冊驗證、
            電郵地址綁定及忘記密碼功能。
        </div>

        <form method="post"
              action="/admin/test-email">

            {{ token() }}

            <button type="submit">
                📧 發送測試電郵
            </button>

        </form>

        <small>
            測試電郵將發送至你的管理員寄件信箱。
        </small>

    </article>
    <article>
        <h2>管理功能</h2>

        <p>
            <a href="/admin/video" class="btn">
                🎬 示範影片管理
            </a>

            <a href="/admin/questions" class="btn">
                題目管理
            </a>

            <a href="/admin/responses" class="btn">
                批改用戶答案
            </a>

            <a href="/admin/payments" class="btn">
                付款審核
            </a>

            <a href="/admin/payment-instructions"
               class="btn">
                付款指示及QR Code
            </a>
        </p>
    </article>

    <article>
        <h2>用戶管理</h2>

        <div class="table-wrap">
        <table>
            <tr>
                <th>ID</th>
                <th>用戶名稱</th>
                <th>狀態</th>
                <th>操作</th>
            </tr>

            {% for x in users %}

            <tr>
                <td>{{ x.id }}</td>
                <td>{{ x.name }}</td>
                <td>{{ x.status }}</td>

                <td>
                    {% for op,label in [
                        ('grant','開通面試'),
                        ('revoke','取消面試'),
                        ('resettrial','重設免費試用'),
                        ('resetrun','清除目前練習')
                    ] %}

                    <form method="post"
                        action="/admin/user/{{ x.id }}/{{ op }}"
                        class="inline"
                        onsubmit="return confirm('確定執行此操作？')">

                        {{ token() }}

                        <button>{{ label }}</button>
                    </form>

                    {% endfor %}
                </td>
            </tr>

            {% endfor %}
        </table>
        </div>
    </article>

    <article>
        <h2>最近訂單</h2>

        <div class="table-wrap">
        <table>
            <tr>
                <th>訂單</th>
                <th>UID</th>
                <th>金額</th>
                <th>狀態</th>
            </tr>

            {% for o in orders %}
            <tr>
                <td>{{ o.ref[:14] }}…</td>
                <td>{{ o.uid }}</td>
                <td>HK${{ '%.2f' % (o.amount/100) }}</td>
                <td>
                    {{ '已開通' if o.paid==1
                       else ('已取消' if o.paid==-1 else '待付款') }}
                </td>
            </tr>
            {% endfor %}
        </table>
        </div>
    </article>

    <a href="/">返回首頁</a>
    """,
        users=users,
        orders=orders,
        question_count=question_count,
        pending_count=pending_count
    )




# ============================================================
# ADMIN PAYMENT MANAGEMENT
# ============================================================

@app.get("/admin/payment-instructions")
def payment_instructions():
    require_admin()

    return page("""
    <article>
        <h1>付款指示管理</h1>

        <a href="/admin">← 管理介面</a>

        <form method="post"
              action="/admin/payment-instructions"
              enctype="multipart/form-data">

            {{ token() }}

            <label>
                轉數快付款指示
                <textarea name="instructions"
                    rows="8">{{ instructions }}</textarea>
            </label>

            {% if qr %}
                <img class="qr"
                    src="/payment-qr"
                    alt="QR Code">

                <label>
                    <input type="checkbox"
                        name="remove_qr" value="1">
                    移除目前QR Code
                </label>
            {% endif %}

            <label>
                上載新QR Code
                <input type="file"
                    name="qr"
                    accept="image/png,image/jpeg">
            </label>

            <button>儲存付款指示</button>
        </form>
    </article>
    """,
        instructions=setting("payment_instructions"),
        qr=setting("payment_qr")
    )


@app.post("/admin/payment-instructions")
def payment_instructions_save():
    require_admin()

    file = request.files.get("qr")

    new_name = None

    if file and file.filename:
        new_name, mime = save_upload(
            file,
            QR_DIR,
            {
                "image/png": "png",
                "image/jpeg": "jpg"
            }
        )

    with db():
        save_setting(
            "payment_instructions",
            request.form.get(
                "instructions", ""
            )[:8000]
        )

        if request.form.get("remove_qr"):
            save_setting("payment_qr", "")

        if new_name:
            save_setting("payment_qr", new_name)

    flash("付款指示已儲存。")

    return redirect(
        "/admin/payment-instructions",
        303
    )


@app.get("/admin/payments")
def admin_payments():
    require_admin()

    rows = all_rows(
        """
        SELECT p.*,u.name AS uname
        FROM payment_proofs p
        JOIN users u ON p.uid=u.id
        ORDER BY p.created DESC
        LIMIT 300
        """
    )

    return page("""
    <h1>付款證明審核</h1>

    <a href="/admin">← 管理介面</a>

    {% for p in rows %}
    <article>

        
        <h2>{{ p.uname }}</h2>

        <div class="notice">
            購買產品：
            {{ '模擬筆試'
               if p.product=='written'
               else '模擬面試' }}
        </div>
        

        <p>提交時間：{{ p.created|hktime }}</p>
        <p>應付金額：HK${{ '%.2f' % (p.amount/100) }}</p>
        <p>備註：{{ p.note }}</p>
        <p>狀態：{{ p.status }}</p>

        {% if p.mime in ['image/png','image/jpeg'] %}
            <img src="/pay/proof/{{ p.id }}"
                style="max-width:100%;max-height:500px">
        {% else %}
            <a href="/pay/proof/{{ p.id }}">
                下載付款證明
            </a>
        {% endif %}

        {% if p.status=='pending' %}
            <p>
                請核實實際收款後才批准。
            </p>

            {{ action(
                '/admin/payments/' ~ p.id ~ '/approve',
                '批准並開通'
            ) }}

            {{ action(
                '/admin/payments/' ~ p.id ~ '/reject',
                '拒絕'
            ) }}
        {% endif %}

        <form method="post"
            action="/admin/payments/{{ p.id }}/delete"
            onsubmit="return confirm('確定刪除付款證明？')">

            {{ token() }}

            <button class="danger">刪除證明</button>
        </form>
    </article>

    {% else %}
        <article>目前沒有付款證明。</article>
    {% endfor %}
    """, rows=rows)


# ============================================================
# ADMIN FPS PAYMENT REVIEW WITH AUTOMATIC EMAIL NOTIFICATION
# ============================================================


# ============================================================
# ADMIN QUESTION MANAGEMENT
# ============================================================

@app.get("/admin/questions")
def admin_questions():
    require_admin()

    rows = all_rows(
        "SELECT * FROM questions ORDER BY section,id"
    )

    return page("""
    <h1>題目管理</h1>

    <a href="/admin">← 返回管理介面</a>

    <article>
        <p>題庫總數：{{ rows|length }} 題</p>

        <a class="btn" href="/admin/questions/new">
            ＋ 新增題目
        </a>
    </article>

    <article>
        <h2>AI 自動生成題目</h2>

        {% if ai_enabled %}

        <form method="post"
              action="/admin/questions/autogen">

            {{ token() }}

            <label>
                題目分類
                <select name="section">
                    {% for key,label in sections.items() %}
                        {% if key != 'news' %}
                            <option value="{{ key }}">
                                {{ label }}
                            </option>
                        {% endif %}
                    {% endfor %}
                </select>
            </label>

            <label>
                數量
                <input type="number" name="count"
                    min="1" max="5" value="3">
            </label>

            <button>生成題目草稿</button>

            <p>
                <small>
                    AI題目預設為停用，請核實內容後再啟用。
                    時事題請手動加入已核實日期及來源。
                </small>
            </p>
        </form>

        {% else %}
            <p>尚未設定 OPENAI_API_KEY。</p>
        {% endif %}
    </article>

    {% for key,label in sections.items() %}

    <article>
        <h2>{{ label }}</h2>

        <div class="table-wrap">
        <table>
            <tr>
                <th>ID</th>
                <th>題目</th>
                <th>狀態</th>
                <th>動作</th>
            </tr>

            {% for q in rows if q.section==key %}
            <tr>
                <td>{{ q.id }}</td>
                <td>{{ q.question }}</td>

                <td>
                    {{ '啟用' if q.enabled else '停用' }}
                </td>

                <td>
                    <a href="/admin/questions/{{ q.id }}/edit">
                        編輯
                    </a>

                    {{ action(
                        '/admin/questions/' ~ q.id ~ '/toggle',
                        '停用' if q.enabled else '啟用'
                    ) }}

                    <form method="post"
                        action="/admin/questions/{{ q.id }}/delete"
                        onsubmit="return confirm('確定刪除此題？')">

                        {{ token() }}
                        <button class="danger">刪除</button>
                    </form>
                </td>
            </tr>
            {% endfor %}
        </table>
        </div>
    </article>
    {% endfor %}
    """,
        rows=rows,
        sections=SECTIONS,
        ai_enabled=bool(OPENAI_API_KEY)
    )


@app.get("/admin/questions/new")
@app.get("/admin/questions/<int:qid>/edit")
def question_form(qid=None):
    require_admin()

    q = {
        "id": 0,
        "section": "intro",
        "question": "",
        "answer": "",
        "follow": "",
        "framework": "",
        "published": "",
        "source": "",
        "enabled": 1
    }

    if qid is not None:
        row = one(
            "SELECT * FROM questions WHERE id=?",
            (qid,)
        )

        if not row:
            abort(404)

        q = dict(row)

        q["follow"] = "\n".join(
            parse_follow(q["follow"])
        )

    return page("""
    <article>
        <h1>{{ '編輯題目' if q.id else '新增題目' }}</h1>

        <a href="/admin/questions">← 題目管理</a>

        <form method="post" action="/admin/questions/save">

            {{ token() }}

            <input type="hidden" name="id" value="{{ q.id }}">

            <label>
                分區
                <select name="section">
                    {% for key,label in sections.items() %}
                    <option value="{{ key }}"
                        {% if q.section==key %}selected{% endif %}>
                        {{ label }}
                    </option>
                    {% endfor %}
                </select>
            </label>

            <label>
                題目
                <textarea name="question"
                    rows="3" required>{{ q.question }}</textarea>
            </label>

            <label>
                參考答案
                <textarea name="answer"
                    rows="8" required>{{ q.answer }}</textarea>
            </label>

            <label>
                追問（每行一條）
                <textarea name="follow"
                    rows="5">{{ q.follow }}</textarea>
            </label>

            <label>
                思考框架
                <textarea name="framework"
                    rows="6">{{ q.framework }}</textarea>
            </label>

            <label>
                新聞日期
                <input type="date" name="published"
                    value="{{ q.published }}">
            </label>

            <label>
                來源
                <input type="url" name="source"
                    value="{{ q.source }}">
            </label>

            <label>
                <input type="checkbox" name="enabled"
                    value="1"
                    {% if q.enabled %}checked{% endif %}>
                啟用題目
            </label>

            <button>儲存題目</button>
        </form>
    </article>
    """, q=q, sections=SECTIONS)


@app.post("/admin/questions/save")
def question_save():
    require_admin()

    qid = request.form.get("id", 0, type=int)

    section = request.form.get("section", "")

    question = request.form.get(
        "question", ""
    ).strip()

    answer = request.form.get(
        "answer", ""
    ).strip()

    framework = request.form.get(
        "framework", ""
    ).strip()

    follow = parse_follow(
        request.form.get("follow", "")
    )

    published = request.form.get(
        "published", ""
    ).strip()

    source = request.form.get(
        "source", ""
    ).strip()

    enabled = int(bool(request.form.get("enabled")))

    if section not in SECTIONS:
        abort(400, "分類不正確。")

    if not question or not answer:
        abort(400, "題目及答案不能留空。")

    if source and not source.startswith("https://"):
        abort(400, "來源必須使用HTTPS。")

    if section == "news":
        try:
            pub_date = date.fromisoformat(published)
        except ValueError:
            abort(400, "請填寫有效新聞日期。")

        if pub_date > datetime.now(HK).date():
            abort(400, "新聞日期不能是未來日期。")

        if not source:
            abort(400, "時事題必須填寫來源。")

    values = (
        section,
        question,
        answer,
        encode(follow),
        framework,
        published,
        source,
        enabled
    )

    with db():
        if qid:
            db().execute(
                """
                UPDATE questions
                SET section=?,question=?,answer=?,
                    follow=?,framework=?,published=?,
                    source=?,enabled=?
                WHERE id=?
                """,
                values + (qid,)
            )

        else:
            db().execute(
                """
                INSERT INTO questions(
                    section,question,answer,follow,
                    framework,published,source,enabled
                )
                VALUES (?,?,?,?,?,?,?,?)
                """,
                values
            )

    flash("題目已成功儲存。")

    return redirect("/admin/questions", 303)


@app.post("/admin/questions/<int:qid>/<op>")
def question_action(qid, op):
    require_admin()

    with db():
        if op == "toggle":
            db().execute(
                """
                UPDATE questions
                SET enabled=1-enabled
                WHERE id=?
                """,
                (qid,)
            )

        elif op == "delete":
            db().execute(
                "DELETE FROM questions WHERE id=?",
                (qid,)
            )

        else:
            abort(400)

    return redirect("/admin/questions", 303)


# ============================================================
# AI QUESTION GENERATION
# ============================================================

@app.post("/admin/questions/autogen")
def generate_questions():
    require_admin()

    if not OPENAI_API_KEY:
        abort(400, "未設定AI功能。")

    section = request.form.get("section", "")

    count = request.form.get(
        "count", 3, type=int
    )

    if section not in SECTIONS or section == "news":
        abort(400, "請選擇有效分區。")

    count = max(1, min(5, count))

    existing = [
        row["question"]
        for row in all_rows(
            """
            SELECT question FROM questions
            WHERE section=? LIMIT 60
            """,
            (section,)
        )
    ]

    prompt = f"""
Generate {count} original interview practice questions
in Traditional Chinese using natural Hong Kong Cantonese.

Section: {SECTIONS[section]}.

Focus on communication, public service, judgement,
teamwork, personal experience and professional conduct.

Do not invent government statistics, current officials,
laws, current events or official announcements.

Return a JSON object with this structure:

{{
  "questions": [
    {{
      "question": "question",
      "answer": "model answer",
      "follow": ["follow up 1", "follow up 2"],
      "framework": "thinking framework"
    }}
  ]
}}

Do not repeat these questions:
{encode(existing)}
"""

    payload = {
        "model": OPENAI_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "response_format": {
            "type": "json_object"
        }
    }

    api_request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=encode(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + OPENAI_API_KEY,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            api_request,
            timeout=25
        ) as result:
            response = json.loads(result.read())

        content = response["choices"][0]["message"]["content"]

        generated = json.loads(content)["questions"]

        if not isinstance(generated, list):
            raise ValueError("Invalid question list.")

        saved = 0

        with db():
            for item in generated[:count]:
                if not isinstance(item, dict):
                    continue

                question = str(
                    item.get("question") or ""
                ).strip()

                answer = str(
                    item.get("answer") or ""
                ).strip()

                if not question or not answer:
                    continue

                if one(
                    """
                    SELECT 1 FROM questions
                    WHERE section=? AND question=?
                    """,
                    (section, question)
                ):
                    continue

                db().execute(
                    """
                    INSERT INTO questions(
                        section,question,answer,follow,
                        framework,enabled
                    )
                    VALUES (?,?,?,?,?,0)
                    """,
                    (
                        section,
                        question,
                        answer,
                        encode(parse_follow(
                            item.get("follow")
                        )),
                        str(item.get("framework") or "")
                    )
                )

                saved += 1

        flash(
            f"已生成 {saved} 題草稿，請核實後啟用。"
        )

    except Exception:
        app.logger.exception(
            "AI question generation failed."
        )

        flash("AI生成失敗，請檢查模型設定及API服務。")

    return redirect("/admin/questions", 303)


# ============================================================
# ADMIN GRADING
# ============================================================

@app.get("/admin/responses")
def admin_responses():
    require_admin()

    rows = all_rows(
        """
        SELECT r.*,u.name AS uname
        FROM responses r
        JOIN users u ON u.id=r.uid
        ORDER BY r.updated DESC
        LIMIT 300
        """
    )

    results = []

    for row in rows:
        item = dict(row)

        if not item["question_text"]:
            run = one(
                """
                SELECT cards FROM runs
                WHERE uid=? AND start=?
                """,
                (row["uid"], row["run_start"])
            )

            if run:
                try:
                    cards = json.loads(run["cards"])

                    item["question_text"] = (
                        cards[row["card_idx"]]["question"]
                    )

                except (
                    ValueError,
                    IndexError,
                    TypeError,
                    KeyError
                ):
                    pass

        results.append(item)

    return page("""
    <h1>批改用戶答案</h1>

    <a href="/admin">← 返回管理介面</a>

    {% for r in rows %}
    <article>

        <small>
            {{ r.uname }} ·
            {{ r.updated|hktime }} ·
            第 {{ r.card_idx+1 }} 題
        </small>

        <h2>
            {{ r.question_text or '舊題目記錄未能取得' }}
        </h2>

        {% if r.text %}
            <p class="pre">{{ r.text }}</p>
        {% endif %}

        {% if r.audio_file %}
            <audio controls src="/audio/{{ r.id }}"></audio>
        {% endif %}

        <form method="post"
              action="/admin/responses/{{ r.id }}/score">

            {{ token() }}

            <label>
                評分（0至100）
                <input type="number" name="score"
                    min="0" max="100"
                    value="{{ r.score if r.score is not none else '' }}">
            </label>

            <label>
                評語
                <textarea name="comment"
                    rows="5">{{ r.comment }}</textarea>
            </label>

            <button>儲存評分</button>
        </form>

        {{ action(
            '/admin/responses/' ~ r.id ~ '/clear',
            '清除評分'
        ) }}

        <form method="post"
            action="/admin/responses/{{ r.id }}/delete"
            onsubmit="return confirm('確定刪除此答案？')">

            {{ token() }}

            <button class="danger">刪除答案</button>
        </form>
    </article>

    {% else %}
        <article>目前沒有用戶答案。</article>
    {% endfor %}
    """, rows=results)


@app.post("/admin/responses/<int:rid>/<op>")
def grade_response(rid, op):
    admin_user = require_admin()

    row = one(
        "SELECT * FROM responses WHERE id=?",
        (rid,)
    )

    if not row:
        abort(404)

    with db():
        if op == "score":
            raw = request.form.get(
                "score", ""
            ).strip()

            score = None

            if raw:
                try:
                    score = int(raw)
                except ValueError:
                    abort(400, "分數格式不正確。")

                if not 0 <= score <= 100:
                    abort(400, "分數必須為0至100。")

            comment = request.form.get(
                "comment", ""
            ).strip()[:4000]

            db().execute(
                """
                UPDATE responses
                SET score=?,comment=?,
                    scored_by=?,scored_at=?
                WHERE id=?
                """,
                (
                    score,
                    comment,
                    admin_user["id"],
                    time.time(),
                    rid
                )
            )

        elif op == "clear":
            db().execute(
                """
                UPDATE responses
                SET score=NULL,
                    comment='',
                    scored_by=NULL,
                    scored_at=NULL
                WHERE id=?
                """,
                (rid,)
            )

        elif op == "delete":
            db().execute(
                "DELETE FROM responses WHERE id=?",
                (rid,)
            )

        else:
            abort(400)

    if op == "delete" and row["audio_file"]:
        path = (
            AUDIO_DIR
            / str(row["uid"])
            / Path(row["audio_file"]).name
        )

        path.unlink(missing_ok=True)

    flash("答案記錄已更新。")

    return redirect("/admin/responses", 303)


# ============================================================
# ERROR PAGES
# ============================================================

@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(413)
@app.errorhandler(429)
@app.errorhandler(503)
def error_page(error):
    message = error.description

    if error.code == 413:
        message = (
            "檔案太大。示範影片上限100MB，"
            "其他上載檔案上限15MB。"
        )

    return page("""
    <article>
        <h1>未能完成操作</h1>

        <p>{{ message }}</p>

        <a class="btn" href="/">返回首頁</a>
    </article>
    """, message=message), error.code


@app.errorhandler(500)
def server_error(error):
    return page("""
    <article>
        <h1>系統暫時未能完成操作</h1>

        <p>
            請稍後再試。
            如問題持續，請聯絡管理員。
        </p>

        <a class="btn" href="/">返回首頁</a>
    </article>
    """), 500


@app.get("/health")
def health():
    one("SELECT 1")

    return {
        "status": "ok",
        "version": "6.0"
    }


# ============================================================
# START APPLICATION
# ============================================================





@app.get("/payment-qr")
def payment_qr():

    filename = setting("payment_qr")

    if not filename:
        abort(404)

    return send_from_directory(
        QR_DIR,
        filename
    )



@app.get("/pay/proof/<int:pid>")
def proof_view(pid):

    current = require_user()

    row = one(
        "SELECT * FROM payment_proofs WHERE id=?",
        (pid,)
    )

    if not row:
        abort(404)

    if (
        row["uid"] != current["id"]
        and not is_admin(current)
    ):
        abort(403)

    return send_from_directory(
        PROOF_DIR / str(row["uid"]),
        row["filename"],
        as_attachment=row["mime"] not in (
            "image/png",
            "image/jpeg"
        )
    )





def v6_email_worker(subject, text):

    try:

        html = (
            '<div style="font-family:Arial;'
            'padding:25px;background:#f2f7f5">'
            '<h2 style="color:#10665c">'
            'IO 筆試及面試練習室'
            '</h2>'
            '<div style="white-space:pre-wrap;'
            'background:white;padding:20px;'
            'border-radius:12px">'
            + escape(text)
            + '</div></div>'
        )

        send_gmail_message(
            recipient=ADMIN_EMAIL,
            subject=subject,
            text_content=text,
            html_content=html
        )

    except Exception as error:

        app.logger.error(
            "Payment notification failed: %s",
            type(error).__name__
        )


def v6_notify_payment(
    uid,
    amount,
    payment_method,
    reference,
    notification_type="completed",
    product="interview"
):

    if not PAYMENT_EMAIL_ENABLED:
        return False

    if not EMAIL_ENABLED or not ADMIN_EMAIL:
        return False

    if (
        notification_type == "pending"
        and not FPS_UPLOAD_EMAIL_ENABLED
    ):
        return False

    try:

        customer = one(
            "SELECT name FROM users WHERE id=?",
            (uid,)
        )

        if not customer:
            return False

        item = PRODUCTS[product]

        price = "HK$" + format(
            amount / 100,
            ",.2f"
        )

        status = (
            "新付款證明待審核"
            if notification_type == "pending"
            else "付款已確認"
        )

        if payment_method.startswith("Stripe") and not LIVE:
            status = "Stripe測試付款"

        subject = (
            "【IO 筆試及面試練習室】"
            + status
            + "｜"
            + item["name"]
            + "｜"
            + price
        )

        text = "\n".join([
            status,
            "",
            "用戶：" + str(customer["name"]),
            "用戶ID：" + str(uid),
            "產品：" + item["name"],
            "金額：" + price,
            "付款方式：" + payment_method,
            "參考編號：" + str(reference),
            "香港時間：" + datetime.now(HK).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "",
            "管理介面：" + BASE + "/admin/payments",
        ])

        PAYMENT_EMAIL_EXECUTOR.submit(
            v6_email_worker,
            subject,
            text
        )

        return True

    except Exception as error:

        app.logger.error(
            "Payment notification queue failed: %s",
            type(error).__name__
        )

        return False





# ============================================================
# IO PLATFORM VERSION 6
# DATABASE INITIALIZATION
# ============================================================

with app.app_context():

    initialize_database()

    initialize_email_database()

    initialize_products(db())

    with db():

        for key,value in {

            "support_email": "",

            "support_hours":
                "星期一至五 10:00–18:00（香港時間）",

            "support_response_time":
                "一般於1至2個工作日內回覆。",

            "privacy_updated":
                "2026-12-16",

        }.items():

            db().execute(
                "INSERT OR IGNORE INTO settings(key,value) "
                "VALUES (?,?)",
                (key,value)
            )

    if "repair_trials_once" in globals():

        repair_trials_once()


# ============================================================
# REGISTER BOTH PRODUCTS
# ============================================================

install_payments(
    app=app,
    db=db,
    one=one,
    all_rows=all_rows,
    page=page,
    require_user=require_user,
    require_admin=require_admin,
    paid=paid,
    setting=setting,
    save_upload=save_upload,
    notify_admin_payment=v6_notify_payment,
    proof_dir=PROOF_DIR,
    base_url=BASE,
    stripe_enabled=STRIPE_ENABLED,
    webhook_secret=WEBHOOK_SECRET,
    live=LIVE
)


install_written_exam(
    app=app,
    db=db,
    one=one,
    all_rows=all_rows,
    page=page,
    require_user=require_user,
    require_admin=require_admin,
    is_admin=is_admin,
    paid=paid
)


# ============================================================
# PRODUCT DASHBOARD
# ============================================================

@app.context_processor
def v6_product_context():

    current = user()

    return {

        "v6_written_access": bool(
            current and (
                is_admin(current)
                or paid(current["id"], "written")
            )
        ),

        "v6_interview_access": bool(
            current and paid(
                current["id"],
                "interview"
            )
        ),

        "v6_written_pending": bool(
            current and pending_payment(
                current["id"],
                "written"
            )
        ),

        "v6_interview_pending": bool(
            current and pending_payment(
                current["id"],
                "interview"
            )
        ),

    }


LAYOUT += """

{% if request.endpoint == 'home' %}

<section class="hero">

    <small>IMMIGRATION OFFICER EXAM PREPARATION</small>

    <h1>IO 筆試及面試練習室</h1>

    <p>
        由筆試到面試，全面準備入境事務主任招聘考試。
    </p>

</section>

<div class="grid">

    <div class="stat">
        <strong>10份</strong>
        模擬試卷
    </div>

    <div class="stat">
        <strong>180題</strong>
        筆試選擇題
    </div>

    <div class="stat">
        <strong>4篇</strong>
        中英文寫作
    </div>

</div>

<div class="grid">

    <article style="border:2px solid #285ea8">

        <h2 style="color:#285ea8">
            📝 IO 模擬筆試
        </h2>

        <div class="price" style="color:#285ea8">
            HK$200.00
        </div>

        <p>一次付款 · 無限次練習</p>

        <ul>
            <li>兩套完整模擬筆試</li>
            <li>10份獨立試卷</li>
            <li>英文運用60題</li>
            <li>中文運用60題</li>
            <li>能力傾向測試60題</li>
            <li>中英文作文4篇</li>
            <li>自動批改及答案分析</li>
            <li>作文分析框架</li>
            <li>個人成績紀錄</li>
        </ul>

        {% if not viewer %}

            <a href="#v6-account"
               class="btn"
               style="background:#285ea8">
                登入／免費註冊
            </a>

        {% elif v6_written_access %}

            <div class="notice">
                ✅ 已開通模擬筆試
            </div>

            <a href="/written"
               class="btn"
               style="background:#285ea8">
                進入筆試中心
            </a>

        {% elif v6_written_pending %}

            <div class="notice warning">
                付款正在審核
            </div>

            <a class="btn" href="/pay/written">
                查看付款紀錄
            </a>

        {% else %}

            <a href="/pay/written"
               class="btn"
               style="background:#285ea8">
                購買筆試 HK$200
            </a>

        {% endif %}

    </article>

    <article style="border:2px solid #10665c">

        <h2>🎤 IO 模擬面試</h2>

        <div class="price">
            HK$450.00
        </div>

        <p>一次付款 · 無限次練習</p>

        <ul>
            <li>六大面試範疇</li>
            <li>28分鐘完整面試</li>
            <li>每次隨機抽取9題</li>
            <li>廣東話、英文及普通話</li>
            <li>詳細參考答案</li>
            <li>作答思考框架</li>
            <li>延伸追問</li>
            <li>錄音及文字作答</li>
            <li>管理員評分功能</li>
        </ul>

        {% if not viewer %}

            <a href="#v6-account" class="btn">
                免費體驗一次面試
            </a>

        {% elif v6_interview_access %}

            <div class="notice">
                ✅ 已開通模擬面試
            </div>

            <a href="#v6-account" class="btn">
                進入面試練習
            </a>

        {% elif v6_interview_pending %}

            <div class="notice warning">
                付款正在審核
            </div>

        {% else %}

            <a href="/pay/interview"
               class="btn">
                購買面試 HK$450
            </a>

        {% endif %}

    </article>

</div>

<div class="notice">

    模擬筆試與模擬面試為獨立產品，
    可分別購買。

    <br>

    免費試用只適用於模擬面試。

</div>

<div id="v6-account"></div>

{% endif %}

{% if request.endpoint == 'admin' %}

<article>

    <h2>筆試及產品管理</h2>

    <a class="btn"
       href="/admin/written">
        📝 作文批改
    </a>

    <a class="btn"
       href="/admin/product-access">
        👤 產品權限管理
    </a>

    <a class="btn"
       href="/written">
        查看模擬筆試
    </a>

</article>

{% endif %}

"""


# ============================================================
# ADMINISTRATOR PRODUCT ACCESS
# ============================================================

@app.get("/admin/product-access")
def v6_product_access():

    require_admin()

    users = all_rows(
        "SELECT id,name FROM users ORDER BY id DESC"
    )

    accounts = []

    for account in users:

        accounts.append({

            "id": account["id"],

            "name": account["name"],

            "interview": paid(
                account["id"],
                "interview"
            ),

            "written": paid(
                account["id"],
                "written"
            ),

        })

    return page("""
    <h1>用戶產品權限管理</h1>

    <a href="/admin">← 返回管理介面</a>

    {% for x in accounts %}

    <article>

        <h2>{{ x.name }}</h2>

        <small>UID: {{ x.id }}</small>

        <h3>🎤 模擬面試</h3>

        {% if x.interview %}

            <div class="notice">已開通</div>

            {{ action(
                '/admin/user/' ~ x.id ~ '/revoke',
                '取消面試'
            ) }}

        {% else %}

            <p>未開通</p>

            {{ action(
                '/admin/user/' ~ x.id ~ '/grant',
                '開通面試'
            ) }}

        {% endif %}

        <hr>

        <h3>📝 模擬筆試</h3>

        {% if x.written %}

            <div class="notice">已開通</div>

            {{ action(
                '/admin/user/' ~ x.id ~ '/revokewritten',
                '取消筆試'
            ) }}

        {% else %}

            <p>未開通</p>

            {{ action(
                '/admin/user/' ~ x.id ~ '/grantwritten',
                '開通筆試'
            ) }}

        {% endif %}

    </article>

    {% endfor %}
    """, accounts=accounts)

# ============================================================
# CUSTOMER PAYMENT CONFIRMATION AND ACTIVATION EMAIL
# IO 筆試及面試練習室
# ============================================================

CUSTOMER_PAYMENT_EMAIL_ENABLED = os.getenv(
    "CUSTOMER_PAYMENT_EMAIL_ENABLED",
    "true"
).strip().lower() in (
    "true",
    "1",
    "yes",
    "on",
)


# ============================================================
# CUSTOMER PRODUCT INFORMATION
# ============================================================

CUSTOMER_EMAIL_PRODUCTS = {

    "interview": {

        "name": "IO 無限次模擬面試",

        "short_name": "模擬面試",

        "icon": "🎤",

        "color": "#10665c",

        "background": "#e3f5ec",

        "destination": "/",

        "button": "立即開始模擬面試",

        "description": (
            "你的模擬面試通行證已成功開通，"
            "現在可以無限次進行模擬面試練習。"
        ),

        "features": [

            "六大面試範疇",

            "28分鐘完整限時模擬面試",

            "每次隨機抽取9條面試題目",

            "廣東話、英文及普通話練習",

            "詳細參考答案",

            "作答思考框架",

            "延伸追問",

            "錄音及文字作答",

            "無限次重新抽題",

        ],

        "tips": [

            "建議先嘗試在不參考答案的情況下完成模擬面試。",

            "善用錄音功能，檢視自己的語速、表達及作答結構。",

            "完成練習後，對照參考答案及思考框架。",

            "針對較弱的部分反覆練習，提升臨場應變能力。",

        ],

    },

    "written": {

        "name": "IO 模擬筆試套裝",

        "short_name": "模擬筆試",

        "icon": "📝",

        "color": "#285ea8",

        "background": "#e8f1ff",

        "destination": "/written",

        "button": "立即開始模擬筆試",

        "description": (
            "你的模擬筆試套裝已成功開通，"
            "現在可以使用兩套完整模擬筆試及相關練習功能。"
        ),

        "features": [

            "Mock Examination Set A",

            "Mock Examination Set B",

            "合共10份獨立模擬試卷",

            "英文運用60題",

            "中文運用60題",

            "能力傾向測試60題",

            "中文寫作2題",

            "英文寫作2題",

            "選擇題自動評分及答案解析",

            "作文參考分析及寫作框架",

            "個人考試成績紀錄",

            "無限次重新練習",

        ],

        "tips": [

            "首次練習時，建議按照指定時間完成整份試卷。",

            "完成試卷後，仔細閱讀答案解析及檢討錯題。",

            "針對較弱的語文或推理範疇進行重點練習。",

            "寫作時先建立文章框架，再限時完成整篇文章。",

            "定期重新練習，比較自己的成績及作答速度。",

        ],

    },

}


# ============================================================
# SEND CUSTOMER ACTIVATION EMAIL
# ============================================================

def send_customer_activation_email(
    uid,
    username,
    recipient,
    product,
    amount,
    payment_method,
    reference,
    confirmed_time,
    support_email
):

    if not CUSTOMER_PAYMENT_EMAIL_ENABLED:

        return False

    if not EMAIL_ENABLED:

        return False

    if product not in CUSTOMER_EMAIL_PRODUCTS:

        raise ValueError(
            "Unknown customer activation product."
        )

    item = CUSTOMER_EMAIL_PRODUCTS[product]

    product_name = item["name"]

    short_name = item["short_name"]

    icon = item["icon"]

    color = item["color"]

    background = item["background"]

    destination = BASE + item["destination"]

    button_text = item["button"]

    description = item["description"]

    formatted_amount = f"HK${amount / 100:,.2f}"

    current_year = datetime.now(HK).year


    # ========================================================
    # EMAIL SUBJECT
    # ========================================================

    subject = (

        "【IO 筆試及面試練習室】"

        "付款已確認｜"

        f"你的{short_name}已成功開通！"

    )


    # ========================================================
    # PLAIN TEXT EMAIL
    # ========================================================

    feature_text = "\n".join(

        "✓ " + feature

        for feature in item["features"]

    )

    tips_text = "\n".join(

        f"{number}. {tip}"

        for number, tip in enumerate(
            item["tips"],
            start=1
        )

    )

    text_content = (

        "IO 筆試及面試練習室\n"

        "========================================\n\n"

        "付款已確認，練習權限已開通！\n\n"

        f"親愛的 {username}：\n\n"

        "多謝你選擇 IO 筆試及面試練習室！\n\n"

        "我們已成功核實你的付款，"
        "並已為你的帳戶開通相關練習權限。\n\n"

        f"{description}\n\n"

        "【訂單資料】\n\n"

        f"用戶名稱：{username}\n"

        f"購買產品：{product_name}\n"

        f"付款金額：{formatted_amount}\n"

        f"付款方式：{payment_method}\n"

        f"訂單編號：{reference}\n"

        f"確認時間：{confirmed_time}（香港時間）\n"

        "使用狀態：已開通\n"

        "練習次數：無限次\n\n"

        "【套裝內容】\n\n"

        f"{feature_text}\n\n"

        "【立即開始練習】\n\n"

        f"{destination}\n\n"

        "如尚未登入，請先登入已購買套裝的帳戶。\n\n"

        "【建議備試方法】\n\n"

        f"{tips_text}\n\n"

        "機會，留俾有準備嘅人。\n\n"

        "每一次練習，都係一次進步嘅機會。\n"

        "祝你備試順利，發揮最佳表現！\n\n"

        "【客戶支援】\n\n"

        f"支援電郵：{support_email}\n\n"

        "如有任何帳戶或使用上的問題，"
        "請聯絡我們並提供訂單編號。\n\n"

        "請勿向任何人提供密碼或電郵驗證碼。\n\n"

        "========================================\n"

        "IO 筆試及面試練習室\n"

        "此電郵由系統自動發送。\n"

        "本平台為獨立備試工具，並非官方教材。"

    )


    # ========================================================
    # HTML ESCAPING
    # ========================================================

    safe_username = escape(str(username))

    safe_product = escape(str(product_name))

    safe_reference = escape(str(reference))

    safe_method = escape(str(payment_method))

    safe_time = escape(str(confirmed_time))

    safe_description = escape(str(description))

    safe_support = escape(
        str(support_email),
        quote=True
    )

    safe_destination = escape(
        destination,
        quote=True
    )

    safe_home = escape(
        BASE,
        quote=True
    )

    safe_button = escape(button_text)


    # ========================================================
    # PRODUCT FEATURES
    # ========================================================

    features_html = "".join(

        f"""
        <tr>

            <td style="
                width:28px;
                vertical-align:top;
                padding:7px 0;
                color:{color};
                font-weight:bold;
                font-size:17px;
            ">

                ✓

            </td>

            <td style="
                padding:7px 0;
                font-size:15px;
                line-height:1.7;
                color:#284a45;
            ">

                {escape(feature)}

            </td>

        </tr>
        """

        for feature in item["features"]

    )


    # ========================================================
    # STUDY TIPS
    # ========================================================

    tips_html = "".join(

        f"""
        <div style="
            margin-bottom:14px;
            font-size:15px;
            line-height:1.8;
            color:#284a45;
        ">

            <strong style="color:{color}">

                {number}.

            </strong>

            {escape(tip)}

        </div>
        """

        for number, tip in enumerate(
            item["tips"],
            start=1
        )

    )


    # ========================================================
    # PROFESSIONAL HTML EMAIL TEMPLATE
    # ========================================================

    html_content = f"""

    <!doctype html>

    <html lang="zh-HK">

    <head>

        <meta charset="utf-8">

        <meta name="viewport"
              content="width=device-width,initial-scale=1">

        <title>付款已確認</title>

    </head>

    <body style="
        margin:0;
        padding:20px 10px;
        background:#f2f7f5;
        color:#193f3b;
        font-family:Arial,'PingFang HK',
        'Microsoft JhengHei',sans-serif;
    ">

        <div style="
            max-width:620px;
            margin:0 auto;
            background:#ffffff;
            border:1px solid #d5e4df;
            border-radius:18px;
            overflow:hidden;
        ">

            <!-- BRAND HEADER -->

            <div style="
                background:#103f3b;
                padding:32px 20px;
                text-align:center;
                color:white;
            ">

                <div style="
                    font-size:12px;
                    letter-spacing:2px;
                    color:#b9dfd5;
                    margin-bottom:10px;
                ">

                    IO EXAM PREPARATION

                </div>

                <h1 style="
                    font-size:25px;
                    line-height:1.5;
                    margin:0;
                    font-weight:bold;
                ">

                    IO 筆試及面試練習室

                </h1>

                <p style="
                    margin:10px 0 0;
                    color:#d8eee7;
                    font-size:14px;
                ">

                    入境事務主任一站式備試平台

                </p>

            </div>


            <div style="
                padding:26px 22px;
                line-height:1.8;
            ">

                <!-- PAYMENT SUCCESS -->

                <div style="
                    text-align:center;
                    background:{background};
                    padding:26px 15px;
                    border-radius:15px;
                    margin-bottom:25px;
                ">

                    <div style="
                        font-size:46px;
                        line-height:1.3;
                        margin-bottom:12px;
                    ">

                        ✅

                    </div>

                    <h2 style="
                        color:{color};
                        font-size:23px;
                        margin:0 0 8px;
                        line-height:1.5;
                    ">

                        付款已確認！

                    </h2>

                    <p style="
                        font-size:17px;
                        color:{color};
                        font-weight:bold;
                        margin:0;
                    ">

                        你的練習權限已成功開通

                    </p>

                </div>


                <!-- GREETING -->

                <p style="font-size:17px">

                    親愛的 <strong>{safe_username}</strong>：

                </p>

                <p>

                    多謝你選擇
                    <strong>IO 筆試及面試練習室</strong>！

                </p>

                <p>

                    我們已成功核實你的付款，
                    並已為你的帳戶開通相關練習權限。

                </p>

                <p>

                    {safe_description}

                </p>


                <!-- PRODUCT SUMMARY -->

                <div style="
                    border:2px solid {color};
                    border-radius:14px;
                    padding:22px 15px;
                    margin:24px 0;
                    text-align:center;
                ">

                    <div style="
                        font-size:36px;
                        margin-bottom:8px;
                    ">

                        {icon}

                    </div>

                    <h2 style="
                        font-size:21px;
                        color:{color};
                        margin:0 0 10px;
                    ">

                        {safe_product}

                    </h2>

                    <div style="
                        display:inline-block;
                        padding:6px 16px;
                        border-radius:24px;
                        background:{background};
                        color:{color};
                        font-size:14px;
                        font-weight:bold;
                    ">

                        ✓ 已開通 · 無限次練習

                    </div>

                </div>


                <!-- ACCESS BUTTON -->

                <div style="
                    text-align:center;
                    margin:28px 0;
                ">

                    <a href="{safe_destination}"

                       style="
                           display:inline-block;
                           padding:16px 32px;
                           border-radius:11px;
                           background:{color};
                           color:#ffffff;
                           text-decoration:none;
                           font-size:18px;
                           font-weight:bold;
                           line-height:1.5;
                       ">

                        {safe_button} →

                    </a>

                    <p style="
                        font-size:13px;
                        color:#617873;
                        margin-top:12px;
                    ">

                        如尚未登入，
                        請先登入已購買套裝的帳戶。

                    </p>

                    <p style="
                        font-size:13px;
                        color:#617873;
                    ">

                        <a href="{safe_home}"
                           style="color:{color}">

                            返回網站首頁

                        </a>

                    </p>

                </div>


                <!-- ORDER DETAILS -->

                <h3 style="
                    color:#103f3b;
                    font-size:19px;
                    margin:28px 0 14px;
                ">

                    📋 訂單資料

                </h3>

                <table role="presentation"
                       style="
                           width:100%;
                           border-collapse:collapse;
                           font-size:14px;
                       ">

                    <tr>

                        <td style="
                            width:34%;
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            用戶名稱

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            overflow-wrap:anywhere;
                        ">

                            {safe_username}

                        </td>

                    </tr>

                    <tr>

                        <td style="
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            購買產品

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">

                            {safe_product}

                        </td>

                    </tr>

                    <tr>

                        <td style="
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            付款金額

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            color:{color};
                            font-weight:bold;
                            font-size:18px;
                        ">

                            {formatted_amount}

                        </td>

                    </tr>

                    <tr>

                        <td style="
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            付款方式

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">

                            {safe_method}

                        </td>

                    </tr>

                    <tr>

                        <td style="
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            訂單編號

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            word-break:break-all;
                            font-size:13px;
                        ">

                            {safe_reference}

                        </td>

                    </tr>

                    <tr>

                        <td style="
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            確認時間

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                        ">

                            {safe_time}

                            <br>

                            <small>香港時間（UTC+8）</small>

                        </td>

                    </tr>

                    <tr>

                        <td style="
                            padding:12px;
                            background:#edf7f3;
                            border:1px solid #d5e4df;
                            font-weight:bold;
                        ">

                            使用狀態

                        </td>

                        <td style="
                            padding:12px;
                            border:1px solid #d5e4df;
                            color:#10665c;
                            font-weight:bold;
                        ">

                            ✅ 已開通

                        </td>

                    </tr>

                </table>


                <!-- PRODUCT FEATURES -->

                <h3 style="
                    color:#103f3b;
                    font-size:19px;
                    margin:30px 0 12px;
                ">

                    {icon} 你現在可以使用以下功能

                </h3>

                <div style="
                    background:#f5f9f8;
                    padding:15px 20px;
                    border-radius:12px;
                ">

                    <table role="presentation"
                           style="
                               width:100%;
                               border-collapse:collapse;
                           ">

                        {features_html}

                    </table>

                </div>


                <!-- STUDY ADVICE -->

                <h3 style="
                    color:#103f3b;
                    font-size:19px;
                    margin:30px 0 12px;
                ">

                    💡 建議備試方法

                </h3>

                <div style="
                    padding:18px;
                    background:#fff8e9;
                    border-radius:12px;
                    border-left:4px solid #d4a84f;
                ">

                    {tips_html}

                </div>


                <!-- MOTIVATIONAL MESSAGE -->

                <div style="
                    margin:28px 0;
                    background:#103f3b;
                    color:white;
                    padding:25px 18px;
                    text-align:center;
                    border-radius:15px;
                ">

                    <p style="
                        font-weight:bold;
                        font-size:19px;
                        margin:0 0 12px;
                        color:#ffffff;
                    ">

                        機會，留俾有準備嘅人。

                    </p>

                    <p style="
                        font-size:15px;
                        color:#d5eee8;
                        line-height:1.9;
                        margin:0;
                    ">

                        每一次練習，
                        都係一次進步嘅機會。

                        <br>

                        祝你備試順利，
                        發揮最佳表現！

                    </p>

                </div>


                <!-- CUSTOMER SUPPORT -->

                <div style="
                    padding:20px;
                    border-radius:12px;
                    background:#f2f7f5;
                    text-align:center;
                ">

                    <h3 style="
                        margin:0 0 10px;
                        color:#103f3b;
                    ">

                        📧 客戶支援

                    </h3>

                    <p style="font-size:14px">

                        如有任何付款、帳戶或使用上的問題，
                        歡迎聯絡我們。

                    </p>

                    <a href="mailto:{safe_support}"

                       style="
                           color:#10665c;
                           font-size:16px;
                           font-weight:bold;
                           text-decoration:underline;
                           overflow-wrap:anywhere;
                       ">

                        {safe_support}

                    </a>

                    <p style="
                        font-size:13px;
                        color:#617873;
                        margin-bottom:0;
                    ">

                        查詢時請提供訂單編號，
                        以便我們盡快跟進。

                        <br>

                        請勿向任何人提供密碼或電郵驗證碼。

                    </p>

                </div>

            </div>


            <!-- EMAIL FOOTER -->

            <div style="
                background:#edf4f2;
                text-align:center;
                padding:24px 15px;
                color:#617873;
                font-size:12px;
                line-height:1.9;
            ">

                © {current_year} IO 筆試及面試練習室

                <br>

                All Rights Reserved.

                <br><br>

                此電郵由系統自動發送。

                <br>

                本平台為獨立備試工具，
                並非香港入境事務處官方教材。

                <br>

                <a href="{safe_home}/privacy"
                   style="color:#10665c">

                    私隱政策 Privacy Policy

                </a>

            </div>

        </div>

    </body>

    </html>

    """


    # ========================================================
    # SEND THROUGH EXISTING GMAIL API
    # ========================================================

    return send_gmail_message(

        recipient=recipient,

        subject=subject,

        text_content=text_content,

        html_content=html_content

    )


# ============================================================
# CUSTOMER ACTIVATION EMAIL BACKGROUND WORKER
# ============================================================

def customer_activation_email_worker(payload):

    try:

        success = send_customer_activation_email(
            **payload
        )

        if success:

            app.logger.info(

                "[CUSTOMER EMAIL SUCCESS] "
                "UID=%s Product=%s Reference=%s",

                payload["uid"],

                payload["product"],

                payload["reference"]

            )

            print(

                "[CUSTOMER EMAIL SUCCESS] "
                f"UID={payload['uid']} "
                f"Product={payload['product']}",

                flush=True

            )

        else:

            app.logger.warning(

                "[CUSTOMER EMAIL] "
                "Customer email not submitted. UID=%s",

                payload["uid"]

            )

    except GmailServiceError as error:

        app.logger.error(

            "[CUSTOMER EMAIL FAILED] "
            "UID=%s Reason=%s",

            payload["uid"],

            error.reason

        )

    except Exception as error:

        app.logger.error(

            "[CUSTOMER EMAIL FAILED] "
            "UID=%s Error=%s",

            payload["uid"],

            type(error).__name__

        )


# ============================================================
# IO CUSTOMER ACTIVATION EMAIL
# VERSION 7.0
# AUTOMATIC PAYMENT CONFIRMATION
# ============================================================

import os
import time
import secrets

from html import escape
from concurrent.futures import ThreadPoolExecutor


CUSTOMER_EMAIL_EXECUTOR = ThreadPoolExecutor(
    max_workers=2,
    thread_name_prefix="customer-activation"
)


# ============================================================
# PRODUCT CONFIGURATION
# ============================================================

ACTIVATION_PRODUCTS = {

    "interview": {

        "name": "IO 無限次模擬面試",

        "icon": "🎤",

        "color": "#10665c",

        "background": "#e3f5ec",

        "destination": "/",

        "button": "立即開始模擬面試",

        "features": [
            "六大面試範疇",
            "28分鐘完整限時模擬面試",
            "每次隨機抽取9條面試題目",
            "廣東話、英文及普通話練習",
            "詳細參考答案及思考框架",
            "延伸追問",
            "錄音及文字作答",
            "無限次重新抽題",
        ],

    },

    "written": {

        "name": "IO 模擬筆試套裝",

        "icon": "📝",

        "color": "#285ea8",

        "background": "#e8f1ff",

        "destination": "/written",

        "button": "立即開始模擬筆試",

        "features": [
            "兩套完整模擬筆試",
            "合共10份獨立試卷",
            "英文運用60題",
            "中文運用60題",
            "能力傾向測試60題",
            "中文寫作2篇",
            "英文寫作2篇",
            "選擇題自動評分及答案解析",
            "中英文作文參考分析框架",
            "個人成績紀錄",
            "無限次重新練習",
        ],

    },

}


# ============================================================
# CUSTOMER EMAIL DELIVERY WORKER
# ============================================================

def activation_email_worker_v7(payload):
    try:
        result = send_customer_activation_email(**payload)
        if not result:
            app.logger.error(
                f"[EMAIL WORKER] returned False "
                f"recipient={payload.get('recipient')} "
                f"product={payload.get('product')}"
            )
        return result
    except Exception as e:
        app.logger.exception(
            f"[EMAIL WORKER] EXCEPTION "
            f"recipient={payload.get('recipient')} "
            f"type={type(e).__name__} msg={e}"
        )
        return False

# ============================================================
# CUSTOMER ACTIVATION NOTIFICATION
# ============================================================

def notify_customer_activation(
    reference,
    payment_method="轉數快 FPS"
):

    try:

        print(
            "[ACTIVATION V7] Notification function called.",
            flush=True
        )

        # ----------------------------------------------------
        # CHECK NOTIFICATION SETTING
        # ----------------------------------------------------

        enabled = os.getenv(
            "CUSTOMER_PAYMENT_EMAIL_ENABLED",
            "true"
        ).strip().lower() in (
            "true", "1", "yes", "on"
        )

        if not enabled:

            print(
                "[ACTIVATION V7 ERROR] "
                "Customer email notifications disabled.",
                flush=True
            )

            return False

        # ----------------------------------------------------
        # CHECK GMAIL
        # ----------------------------------------------------

        if not EMAIL_ENABLED:

            print(
                "[ACTIVATION V7 ERROR] "
                "Gmail configuration incomplete.",
                flush=True
            )

            return False

        print(
            "[ACTIVATION V7] Gmail configuration available.",
            flush=True
        )

        # ----------------------------------------------------
        # FIND CONFIRMED ORDER
        # ----------------------------------------------------

        order = one(
            """
            SELECT
                o.ref,
                o.uid,
                o.amount,
                o.product,
                o.paid,

                u.name,
                u.email,
                u.email_verified

            FROM orders AS o

            INNER JOIN users AS u

            ON u.id=o.uid

            WHERE o.ref=?

            AND o.paid=1

            LIMIT 1
            """,
            (reference,)
        )

        if order is None:

            print(
                "[ACTIVATION V7 ERROR] "
                "Confirmed order not found.",
                flush=True
            )

            return False

        uid = order["uid"]

        product = order["product"]

        username = order["name"]

        amount = int(order["amount"])

        recipient = str(
            order["email"] or ""
        ).strip()

        verified = order["email_verified"]

        print(
            f"[ACTIVATION V7] "
            f"Order found. "
            f"UID={uid} "
            f"Product={product} "
            f"EmailPresent={bool(recipient)} "
            f"Verified={verified}",
            flush=True
        )

        # ----------------------------------------------------
        # VALIDATE CUSTOMER ACCOUNT
        # ----------------------------------------------------

        if not recipient:

            print(
                f"[ACTIVATION V7 ERROR] "
                f"UID={uid} has no linked email.",
                flush=True
            )

            return False

        if verified != 1:

            print(
                f"[ACTIVATION V7 ERROR] "
                f"UID={uid} email is not verified.",
                flush=True
            )

            return False

        if product not in ACTIVATION_PRODUCTS:

            print(
                f"[ACTIVATION V7 ERROR] "
                f"Invalid product={product}",
                flush=True
            )

            return False

        if amount <= 0:

            print(
                f"[ACTIVATION V7] "
                f"Complimentary order skipped. UID={uid}",
                flush=True
            )

            return False

        try:

            recipient = validate_email(
                recipient,
                check_deliverability=False,
                allow_smtputf8=False
            ).normalized

        except EmailNotValidError:

            print(
                f"[ACTIVATION V7 ERROR] "
                f"Invalid email format. UID={uid}",
                flush=True
            )

            return False

        # ----------------------------------------------------
        # PRODUCT DETAILS
        # ----------------------------------------------------

        item = ACTIVATION_PRODUCTS[product]

        product_name = item["name"]

        color = item["color"]

        background = item["background"]

        icon = item["icon"]

        button_text = item["button"]

        amount_text = f"HK${amount / 100:,.2f}"

        website = BASE.rstrip("/")

        destination = website + item["destination"]

        support = (
            os.getenv(
                "SUPPORT_EMAIL",
                "admin@dsinterviewroom.com"
            ).strip()
            or "admin@dsinterviewroom.com"
        )

        timestamp = datetime.now(HK).strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        subject = (
            "【IO 筆試及面試練習室】"
            f"付款已確認｜{product_name}已成功開通！"
        )

        # ----------------------------------------------------
        # PLAIN TEXT EMAIL
        # ----------------------------------------------------

        feature_text = "\n".join(
            "✓ " + feature
            for feature in item["features"]
        )

        text_content = (

            "IO 筆試及面試練習室\n"

            "================================\n\n"

            f"親愛的 {username}：\n\n"

            "多謝你選擇 IO 筆試及面試練習室！\n\n"

            "我們已成功核實你的付款，"
            "並已為你的帳戶開通相關練習權限。\n\n"

            f"購買產品：{product_name}\n"

            f"付款金額：{amount_text}\n"

            f"付款方式：{payment_method}\n"

            f"訂單編號：{reference}\n"

            f"通知時間：{timestamp}（香港時間）\n"

            "使用狀態：已開通\n"

            "練習次數：無限次\n\n"

            "【套裝內容】\n\n"

            f"{feature_text}\n\n"

            "【立即開始練習】\n\n"

            f"{destination}\n\n"

            "如尚未登入，請先登入購買套裝的帳戶。\n\n"

            "機會，留俾有準備嘅人。\n"

            "每一次練習，都係一次進步嘅機會。\n\n"

            "祝你備試順利，發揮最佳表現！\n\n"

            f"客戶支援：{support}\n\n"

            "此電郵由系統自動發送。"

        )

        # ----------------------------------------------------
        # HTML EMAIL
        # ----------------------------------------------------

        features_html = "".join(

            f"""
            <div style="
                padding:8px 0;
                font-size:15px;
                color:#193f3b;
            ">

                <strong style="color:{color}">

                    ✓

                </strong>

                {escape(feature)}

            </div>
            """

            for feature in item["features"]

        )

        details = [

            ("用戶名稱", username),

            ("購買產品", product_name),

            ("付款金額", amount_text),

            ("付款方式", payment_method),

            ("訂單編號", reference),

            ("通知時間", timestamp + "（香港時間）"),

            ("使用狀態", "✅ 已開通"),

            ("練習次數", "無限次"),

        ]

        table_html = "".join(

            f"""
            <tr>

                <td style="
                    width:32%;
                    padding:12px;
                    background:#edf7f3;
                    border:1px solid #d5e4df;
                    font-weight:bold;
                ">

                    {escape(str(label))}

                </td>

                <td style="
                    padding:12px;
                    border:1px solid #d5e4df;
                    overflow-wrap:anywhere;
                ">

                    {escape(str(value))}

                </td>

            </tr>
            """

            for label, value in details

        )

        html_content = f"""

        <!doctype html>

        <html lang="zh-HK">

        <head>

            <meta charset="utf-8">

            <meta name="viewport"
                  content="width=device-width,initial-scale=1">

        </head>

        <body style="
            background:#f2f7f5;
            font-family:Arial,sans-serif;
            color:#193f3b;
            padding:20px 10px;
            margin:0;
        ">

            <div style="
                max-width:620px;
                margin:auto;
                background:white;
                border-radius:18px;
                border:1px solid #d5e4df;
                overflow:hidden;
            ">

                <div style="
                    background:#103f3b;
                    text-align:center;
                    padding:30px 18px;
                    color:white;
                ">

                    <h1 style="
                        margin:0;
                        font-size:24px;
                    ">

                        IO 筆試及面試練習室

                    </h1>

                    <p style="
                        margin:10px 0 0;
                        color:#d9eee9;
                        font-size:14px;
                    ">

                        入境事務主任一站式備試平台

                    </p>

                </div>

                <div style="
                    padding:25px 20px;
                    line-height:1.8;
                ">

                    <div style="
                        background:{background};
                        border-radius:15px;
                        text-align:center;
                        padding:24px 12px;
                    ">

                        <div style="font-size:45px">

                            ✅

                        </div>

                        <h2 style="
                            font-size:24px;
                            margin:10px 0;
                            color:{color};
                        ">

                            付款已確認！

                        </h2>

                        <p style="
                            font-weight:bold;
                            font-size:17px;
                            color:{color};
                        ">

                            你的練習權限已成功開通

                        </p>

                    </div>

                    <p>

                        親愛的
                        <strong>{escape(str(username))}</strong>：

                    </p>

                    <p>

                        多謝你選擇 IO 筆試及面試練習室！

                    </p>

                    <p>

                        我們已成功核實你的付款，
                        並已為你的帳戶開通以下練習套裝。
                        你現在可以登入平台，立即開始備試。

                    </p>

                    <div style="
                        border:2px solid {color};
                        border-radius:14px;
                        padding:20px;
                        margin:24px 0;
                        text-align:center;
                    ">

                        <div style="font-size:36px">

                            {icon}

                        </div>

                        <h2 style="
                            font-size:21px;
                            color:{color};
                        ">

                            {escape(product_name)}

                        </h2>

                        <strong style="color:{color}">

                            ✓ 已開通 · 無限次練習

                        </strong>

                    </div>

                    <div style="
                        text-align:center;
                        margin:25px 0;
                    ">

                        <a href="{escape(destination, quote=True)}"

                           style="
                               display:inline-block;
                               background:{color};
                               padding:16px 30px;
                               border-radius:10px;
                               color:white;
                               font-weight:bold;
                               text-decoration:none;
                               font-size:17px;
                           ">

                            {escape(button_text)} →

                        </a>

                        <p style="
                            font-size:13px;
                            color:#617873;
                        ">

                            如尚未登入，
                            請先登入購買套裝的帳戶。

                        </p>

                    </div>

                    <h3>📋 你的訂單資料</h3>

                    <table style="
                        width:100%;
                        border-collapse:collapse;
                        font-size:14px;
                    ">

                        {table_html}

                    </table>

                    <h3 style="margin-top:28px">

                        {icon} 你可以使用以下功能

                    </h3>

                    <div style="
                        background:#f5f9f8;
                        border-radius:12px;
                        padding:18px;
                    ">

                        {features_html}

                    </div>

                    <div style="
                        margin:28px 0;
                        background:#103f3b;
                        color:white;
                        padding:25px 18px;
                        text-align:center;
                        border-radius:15px;
                    ">

                        <h3 style="
                            color:white;
                            margin:0 0 12px;
                        ">

                            機會，留俾有準備嘅人。

                        </h3>

                        <p style="
                            color:#d9eee9;
                            margin:0;
                        ">

                            每一次練習，
                            都係一次進步嘅機會。

                            <br>

                            祝你備試順利，
                            發揮最佳表現！

                        </p>

                    </div>

                    <div style="
                        text-align:center;
                        border-radius:12px;
                        background:#f2f7f5;
                        padding:20px;
                    ">

                        <h3>📧 客戶支援</h3>

                        <p>

                            如有任何問題，歡迎聯絡我們。

                        </p>

                        <a href="mailto:{escape(support, quote=True)}"

                           style="
                               color:#10665c;
                               font-weight:bold;
                           ">

                            {escape(support)}

                        </a>

                        <p style="
                            font-size:13px;
                            color:#617873;
                        ">

                            查詢時請提供訂單編號。
                            <br>
                            請勿提供密碼或電郵驗證碼。

                        </p>

                    </div>

                    <p style="
                        font-size:12px;
                        color:#617873;
                        text-align:center;
                        margin-top:25px;
                    ">

                        © {datetime.now(HK).year}
                        IO 筆試及面試練習室

                        <br>

                        此電郵由系統自動發送。

                        <br>

                        本平台為獨立備試工具，
                        並非官方教材。

                    </p>

                </div>

            </div>

        </body>

        </html>

        """

        # ----------------------------------------------------
        # SUBMIT BACKGROUND EMAIL
        # ----------------------------------------------------
        
        payload = {
    "uid": uid,
    "username": username,          # 见下方说明
    "recipient": recipient,
    "product": product,
    "amount": int(amount),
    "payment_method": payment_method,
    "reference": str(reference),
    "confirmed_time": datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S"),
    "support_email": get_support_email(),
}

        CUSTOMER_EMAIL_EXECUTOR.submit(
            activation_email_worker_v7,
            payload
        )

        print(
            f"[ACTIVATION V7 QUEUED] "
            f"UID={uid} Product={product}",
            flush=True
        )

        return True

    except Exception as error:

        app.logger.exception(
            "[ACTIVATION V7 EXCEPTION] "
            "Failed to prepare customer email. Error=%s",
            type(error).__name__
        )

        return False


# ============================================================
# ADMINISTRATOR RESEND CUSTOMER EMAIL
# ============================================================

@app.post("/admin/resend-activation/<reference>")
def admin_resend_activation(reference):

    require_admin()

    order = one(
        """
        SELECT ref,uid,amount,product,paid

        FROM orders

        WHERE ref=?

        AND paid=1

        AND amount>0
        """,
        (reference,)
    )

    if not order:

        abort(
            404,
            "找不到有效的已付款訂單。"
        )

    if not reference.startswith("proof-"):

        abort(
            400,
            "此功能目前只適用於已批准的FPS訂單。"
        )

    cooldown_key = "activation_resend_" + reference

    now = time.time()

    with db():

        db().execute("BEGIN IMMEDIATE")

        previous = float(
            setting(cooldown_key, "0")
        )

        if now - previous < 60:

            flash(
                "請等待60秒後再次發送通知。"
            )

            return redirect("/admin", 303)

        save_setting(
            cooldown_key,
            str(now)
        )

    success = notify_customer_activation(

        reference=reference,

        payment_method="轉數快 FPS"

    )

    if success:

        flash(
            "✅ 客戶開通通知已加入發送佇列。"
        )

    else:

        flash(
            "❌ 未能安排客戶通知，"
            "請查看Render Logs內的 ACTIVATION V7 訊息。"
        )

    return redirect("/admin", 303)
    
# ============================================================
# ADMIN TEST CUSTOMER ACTIVATION EMAIL
# ============================================================

@app.post("/admin/test-activation-email/<product>")
def admin_test_activation_email(product):

    require_admin()

    if product not in CUSTOMER_EMAIL_PRODUCTS:

        abort(404)

    if not EMAIL_ENABLED:

        flash(
            "Gmail API尚未設定完成。"
        )

        return redirect("/admin", 303)

    if not ADMIN_EMAIL:

        flash(
            "尚未設定管理員電郵地址。"
        )

        return redirect("/admin", 303)

    if not CUSTOMER_PAYMENT_EMAIL_ENABLED:

        flash(
            "客戶付款通知功能已停用。"
        )

        return redirect("/admin", 303)

    now = time.time()

    with db():

        db().execute("BEGIN IMMEDIATE")

        key = "last_activation_test_" + product

        previous = float(
            setting(key, "0")
        )

        if now - previous < 30:

            flash(
                "請等待30秒後再次測試。"
            )

            return redirect("/admin", 303)

        save_setting(
            key,
            str(now)
        )

    try:

        amount = (

            20000

            if product == "written"

            else 45000

        )

        result = send_customer_activation_email(

            uid=0,

            username="Oliver（測試帳戶）",

            recipient=ADMIN_EMAIL,

            product=product,

            amount=amount,

            payment_method="測試付款（沒有實際交易）",

            reference="TEST-" + secrets.token_hex(6),

            confirmed_time=datetime.now(HK).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            support_email=get_support_email(),

        )

        if result:

            flash(

                "✅ Gmail已接受客戶開通測試電郵，"

                "請檢查管理員信箱及垃圾郵件。"

            )

        else:

            flash(
                "未能發送測試電郵。"
            )

    except Exception as error:

        app.logger.error(

            "[ACTIVATION TEST FAILED] %s",

            type(error).__name__

        )

        flash(

            "❌ 測試電郵發送失敗，"

            "請檢查Gmail API設定及Render Logs。"

        )

    return redirect("/admin", 303)
# ============================================================
# FINAL APPLICATION STARTUP
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )

