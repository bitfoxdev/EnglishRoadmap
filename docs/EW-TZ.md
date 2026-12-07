# EW so'zlarini to'ldirish bo'yicha texnik topshiriq (TZ)

EW1 va EW2 to'liq tayyor (har biri 600 so'z). **EW3–EW6** shu hujjatga qarab to'ldiriladi.

**Yangi chatda davom etish:** `docs/EW-TZ.md ni o'qi va EW3 ni davom ettir` deb yozing. Keyingi unit 1-bo'limdagi jadvaldan olinadi. Foydalanuvchiga o'zbekcha, qisqa va sodda tilda javob bering.

Ishni boshlashdan oldin hujjatni to'liq o'qing. Qoida o'zgarsa, avval shu faylni yangilang.

## 1. Hozirgi holat (2026-12-07)

| Kitob | Daraja | So'z | To'liq dars | Qisqa izoh | Transkripsiya |
|---|---|---|---|---|---|
| EW1 | A1–A2 | 600 | Unit 1–30 (600) | 0 | 600 |
| EW2 | B1 | 600 | Unit 1–30 (600) | 0 | 600 |
| EW3 | B1–B1+ | 601 | 0 | 0 | 0 |
| EW4 | B1+–B2 | 600 | 0 | 0 | 0 |
| EW5 | B2 | 600 | 0 | 0 | 0 |
| EW6 | B2 | 600 | 0 | 0 | 0 |

Har bosqichdan keyin shu jadvalni yangilang.

**Tartib:** foydalanuvchi aytgan kitob va unitdan boshlanadi. Bir bosqichda **2 unit** (40 so'z).

## 2. So'zlar qayerdan olinadi

- Unit so'zlarini ko'rish: `python scripts/ew.py words ew2 1`
- Manba: `public/plan.json` → `days[].tasks[]`. Kitob nomi `b` (masalan `4000 Essential English Words 2`), unit `t` boshida (`Unit 1: ...`), so'zlar `w`.
- Unitdagi tartib rejadagi tartib bilan bir xil bo'lsin. So'z `title` rejadagidek aynan yoziladi.
- Har unitda 20 so'z. Istisno: **EW3 Unit 24** da 21 so'z.
- `etc.` va `vice versa` kabi nuqtali va ikki so'zli yozuvlar bor, ularning sahifasi ochilishini alohida tekshiring.
- Ba'zi so'zlar ikki kitobda uchraydi (masalan `scare`, `task`, `sort`, `found`, `subject`). Har kitobda o'z darsi bo'ladi, transkripsiya esa bitta.

## 3. Bitta so'z yozuvi

`data/seed.json` ichidagi `"workbook"` ro'yxatiga qo'shiladi:

```json
{
 "id": "ew2-1-1",
 "book": "ew2",
 "unit": 1,
 "kind": "word",
 "title": "anxious",
 "pos": "adjective",
 "uz": "xavotirli; intiq",
 "body": "## Ma'nosi\n...",
 "updated": "seed:1"
}
```

| Maydon | Qoida |
|---|---|
| `id` | `{kitob}-{unit}-{tartib raqami 1..20}` |
| `pos` | `noun`, `verb`, `adjective`, `adverb`, `pronoun`, `preposition`, `conjunction`, `phrase`. Bir nechta bo'lsa vergul bilan: `verb, noun` |
| `uz` | Qisqa tarjima. Turli ma'nolar `;` bilan ajratiladi |
| `body` | Dars matni (4–6-bo'limlar) |
| `updated` | Yangi yozuv: `seed:1`. Tayyor yozuvni o'zgartirsangiz **raqamni oshiring**, aks holda baza yangilanmaydi |

## 4. Dars tuzilishi

Tartib bilan:

| # | Bo'lim | Majburiy | Ichida nima bo'ladi |
|---|---|---|---|
| 1 | `## Ma'nosi` | ha | 1–2 gap izoh, shakllari, talaffuz eslatmasi (kerak bo'lsa), umumiy jadval |
| 2 | `## 1. ...`, `## 2. ...`, `## 3. ...` | ha, 2–5 ta | Har biri bitta qolip: formula, bitta qisqa tushuntirish, misollar jadvali |
| 3 | `## Qaysi fe'llar bilan keladi` yoki `## Qaysi so'zlar bilan keladi` | tavsiya | Fe'l yoki birikma, gap, tarjima |
| 4 | `## Suhbatda` | har ikki so'zdan birida | 2 qatorlik tabiiy suhbat |
| 5 | Qo'shimcha: farqi, so'z oilasi, foydali iboralar, `Writing uchun` | kerak bo'lsa | Adashtiriladigan so'zlar jadvali, IELTS uchun gap |
| 6 | `## Ko'p uchraydigan xatolar` | ha | Xato, to'g'ri, sabab (2–4 qator) |
| 7 | `? ...` savollar | ha, 2–3 ta | "O'zingizni sinang" bo'limi avtomatik chiqadi |

**Hajm** (tayyor 140 so'z bo'yicha): 5–8 bo'lim, 2–5 formula, 5–8 jadval, taxminan 2000 belgi (1700–3100).

### So'z turkumiga qarab

| Turkum | Albatta yozing |
|---|---|
| fe'l | Shakllari (-s, o'tgan zamon, III shakl, -ing), qaysi predlog va to'ldiruvchi bilan kelishi, davom zamonida ishlatilmasa shuni |
| ot | Sanaladimi, ko'pligi, artikl, **qaysi fe'llar bilan kelishi** |
| sifat | Predlogi (`of`, `about`, `with`), qiyosiy shakli, ravishi, qaysi fe'ldan keyin kelishi (be, feel, look) |
| ravish | Gapdagi o'rni, sifati bilan farqi |
| predlog, bog'lovchi, olmosh | Keyin nima kelishi, o'xshash so'zlardan farqi |

Ikki turkumli so'zda (`verb, noun`) **har turkumga alohida qolip** bo'lsin.

## 5. Matn sintaksisi

````text
## Sarlavha                      bo'lim (yon panelda ko'rinadi)
**qalin**                        har qatorda juft bo'lsin
= nervous + about + [ot / -ing]  formula
> Eslatma matni                  ajratilgan eslatma
| Ustun | Ustun |                jadval: sarlavha, ajratuvchi, kamida 1 qator
|---|---|
| a | b |
A: Are you ready? | Tayyormisiz? suhbat: inglizcha | o'zbekcha
B: Almost. | Deyarli.
? Men hayajondaman. = I am nervous.   savol: o'zbekcha = inglizcha
````

- Jadvalda hamma qatorda ustunlar soni bir xil. Katak ichida `|` belgisi bo'lmaydi.
- Xatolar jadvali sarlavhasi aynan shunday: `| ❌ Xato | ✓ To'g'ri | Nega |`.
- Savolning o'zbekcha qismida `=` belgisi bo'lmaydi.

## 6. Formula va atamalar

- Qismlar ` + ` bilan ajratiladi.
- O'zgaradigan qism `[ ]` ichida: `[kim]`, `[ot / -ing]`, `[ega + fe'l]`. Ixtiyoriy qism: `(to + [kimga])`.
- Bir qatorda ikki formula **ikkita probel, `/`, ikkita probel** bilan ajratiladi: `= tell + a secret  /  keep + a secret`.
- Qavs ichiga inglizcha variantlar ham yoziladi: `[story / film / book]`. Ular tarjima qilinmaydi.
- Formula boshidagi `[kim]` va `[nima]` ega deb, keyingilari to'ldiruvchi deb ko'rsatiladi.

Quyidagi atamalar saytda avtomatik ravishda **inglizcha nomi, o'zbekcha izohi va misollari** bilan chiqadi. Aynan shu yozuvni ishlating:

| Formulada yozing | Saytda chiqadi | Misol |
|---|---|---|
| `ot` | noun | dog, school |
| `ism` | name (proper noun) | Ali, John |
| `olmosh` | object pronoun | me, him, her, us, them |
| `ega` | subject | I, he, she, they |
| `kim`, `kimni`, `kimga` | person | me, him, Ali |
| `nima` | thing | it, this |
| `fe'l` | verb | go, read |
| `asosiy shakl` | base form | go, be |
| `-ing`, `fe'l + ing` | -ing form (gerund) | going, reading |
| `III shakl` | past participle (V3) | gone, seen |
| `Past simple` | past simple (V2) | went, saw |
| `sifat` | adjective | big, good |
| `eng ... sifat` | superlative adjective | best, tallest |
| `ko'plik ot` | plural noun | books, children |
| `eng ... ko'plik ot` | superlative + plural noun | best students |
| `sanalmaydigan ot` | uncountable noun | water, advice |
| `gap` | clause (subject + verb) | he is at home |
| `to'liq gap` | full sentence | It is late. |
| `sabab gap`, `natija gap` | reason / result clause | |
| `harakat fe'li` | action verb | drive, walk |
| `son`, `tartib son` | number, ordinal number | two, fifth |

Ma'no so'zlari (`joy`, `vaqt`, `narsa`, `odam`, `mavzu`, `sabab`, `xavf` va boshqalar) faqat tarjima bilan chiqadi. To'liq ro'yxat `index.html` dagi `const TERMS` va `const WORDS` ichida.

**Yangi o'zbekcha atama** ishlatsangiz, uni `WORDS` ga (`o'zbekcha: inglizcha`) yoki grammatik atama bo'lsa `TERMS` ga `[inglizcha, o'zbekcha, English izoh, o'zbekcha izoh, misollar]` ko'rinishida qo'shing. Ikkala `index.html` ga ham.

## 7. Yozish qoidalari

**Foydalanuvchi talablari:**
- Tajribali o'qituvchi kabi **batafsil** tushuntiring.
- Mayda savollarga ham javob bering. Masalan, "odam" desangiz, u **ism, olmosh yoki ot** bo'lishini misol bilan ko'rsating.
- Birikmalar tagida shu birikmali gaplar va **tarjimasi** bo'lsin.
- Fe'lni birikmalari bilan, boshqa turkumni esa **birga keladigan fe'llari** bilan bering.
- Jadval va formatlardan foydalaning, uzun matn yozmang.

**Sifat:**
- Misol gaplarni o'zingiz yozing, kitobdan ko'chirmang.
- Gaplar kitob darajasiga mos bo'lsin (EW2 uchun B1, EW5–6 uchun B2). Yuqori darajada gaplar biroz uzunroq va akademikroq.
- Tarjima tabiiy va aniq bo'lsin.
- **To'g'ri inglizchani xato deb yozmang.** Xatolar jadvaliga faqat aniq noto'g'ri shakllar kiradi. Ikkilansangiz, boshqa xatoni tanlang.
- Britaniya va Amerika farqi bo'lsa, ayting. EW kitoblari Amerikacha imlo ishlatadi.
- O'zbekchada tutuq belgisi oddiy `'` (masalan `o'qituvchi`). **Kirill harf aralashmasin.**

## 8. Transkripsiya

`index.html` dagi `const IPA` ichiga, ikkala faylga ham. Kalit: so'z kichik harfda.

```json
"anxious": [["", "ˈæŋkʃəs", "ˈæŋkʃəs"]]
```

Tartib: `[belgi, Britaniya, Amerika, aytiladigan matn]`. To'rtinchisi faqat ikki xil o'qiladigan so'zda:

```json
"tear": [["fe'l", "teə(r)", "ter", "to tear"], ["ot", "tɪə(r)", "tɪr", "a tear in my eye"]]
```

| Qoida | Misol |
|---|---|
| `/ /` belgilari yozilmaydi | `ˈklevə(r)` |
| Ikki va undan ko'p bo'g'inda urg'u `ˈ` majburiy | `əˈfreɪd` |
| Britaniyada so'z oxiridagi r qavsda | `ˈevə(r)` → Amerika `ˈevər` |
| Amerikada `ɒ` va `əʊ` yo'q | `hɑːt`, `ɡoʊ` |
| `g` o'rniga `ɡ` | `ɡrəʊ` |
| Turkumga qarab o'qilishi o'zgarsa, ikkala variant | record, present, increase, contrast |

Ovoz uchun hech narsa qo'shish shart emas, brauzer o'qiydi.

## 9. Ish tartibi

Vaqtinchalik papka: `%TEMP%/ew-work` (skript o'zi yaratadi).

1. So'zlarni oling: `python scripts/ew.py words ew2 9-10`.
2. Har unit uchun vaqtinchalik papkada ikki fayl yozing:
   - `md_ew2_9.txt`: har so'z `@@ so'z` qatoridan boshlanadi, keyin dars matni.
   - `meta_ew2_9.json`: `{"so'z": ["turkum", "tarjima", "Britaniya IPA", "Amerika IPA"]}`, matndagi tartibda.
3. Qo'shing: `python scripts/ew_add.py ew2 9 10`. Skript o'zi bajaradi: matnni tekshiradi, `seed.json` va ikkala `index.html` ga qo'shadi (zaxira bilan), loyiha nusxasida brauzerda sinaydi (1280px va 390px), so'ng bazadan zaxira olib uni yangilaydi.
4. Skript ro'yxat qilgan yangi formula so'zlaridan o'zbekchalarini qo'shing: `python scripts/ew_term.py terms.json`.
5. Ikki xil o'qiladigan so'z (permit, record) transkripsiyasini 8-bo'limdagi ko'rinishda qo'lda qo'ying: `ew_add.py` mavjud yozuvga tegmaydi.
6. Xatolar jadvallarini qayta o'qing. Tuzatish kerak bo'lsa, `md_...txt` ni o'zgartirib, `ew_add.py` ni qayta ishga tushiring.
7. Oxirgi tekshiruv: `python scripts/ew.py check ew2 1-10`.
8. 1-bo'limdagi holat jadvalini yangilang.

`%TEMP%` tozalangan bo'lsa, eski `md_` fayllar yo'qoladi. Tayyor darsni tuzatish uchun `data/seed.json` dagi `body` ni o'zgartirib, `updated` raqamini oshiring va `python -c "import app; app.init_db()"` ni ishga tushiring.

**Eslatma:**
- `git push` faqat foydalanuvchi so'raganda.
- Vercel versiyasi `data/seed.json` ni o'qimaydi, yangi so'zlar u yerga o'zi chiqmaydi.
- Bash heredoc `\\` belgilarini buzadi, teskari chiziqli skriptni fayl yozish vositasi bilan yarating.

## 10. Tekshiruv ro'yxati

**Matn (`scripts/ew.py` avtomatik tekshiradi):**
- [ ] Unitdagi so'zlar ro'yxati va tartibi rejadagidek
- [ ] Matn `## Ma'nosi` bilan boshlanadi
- [ ] Kamida 4 bo'lim, 2 formula, 2 savol
- [ ] `## Ko'p uchraydigan xatolar` va `❌` jadvali bor
- [ ] Jadvallarda ustunlar soni teng
- [ ] `**` har qatorda juft, `[ ]` formulada juft
- [ ] Suhbat qatorlarida ` | ` bor
- [ ] Kirill harf yo'q
- [ ] Formuladagi har o'zbekcha atama `TERMS` yoki `WORDS` da bor (dastur yangi so'zlarni ro'yxat qiladi, o'zbekchasi bor-yo'qligini **o'zingiz ko'ring**)
- [ ] Har so'zga transkripsiya bor, urg'u belgisi tushmagan

**Brauzerda:**
- [ ] Har so'z sahifasi ochiladi, bo'limlar yon panelda
- [ ] Sahifada `**`, `|`, `[ ]`, `undefined` kabi xom belgi yo'q
- [ ] Transkripsiya va ikki ovoz tugmasi ko'rinadi
- [ ] Telefon kengligida yon tomonga surilmaydi
- [ ] Konsolda xato yo'q
- [ ] Kitob sahifasida unit **Batafsil** deb belgilangan

## 11. To'liq namuna

EW1, Unit 2, `nervous` (`adjective`, "hayajonlangan, asabiy"):

````text
## Ma'nosi
**nervous** — muhim ish oldidan **hayajonlangan**, xavotirda. Sifat.
Qiyosiy: **more nervous**. Ravishi: nervous**ly**. Ot: **nerves** (asab).

| So'z | His | Misol |
|---|---|---|
| **nervous** | ish oldidan hayajon | nervous before the exam |
| worried | muammodan xavotir | worried about my friend |
| excited | quvonchli hayajon | excited about the trip |
| angry | jahl | angry with me |

## 1. nervous about
= nervous + about + [ot / olmosh / -ing]
Nimadan hayajonlanayotganingiz **about** bilan aytiladi.

| about dan keyin | Gap | Tarjima |
|---|---|---|
| ot | I am **nervous about the exam**. | Imtihondan hayajonlanyapman. |
| -ing | She is **nervous about speaking** English. | U inglizcha gapirishdan hayajonlanadi. |
| olmosh | Don't be **nervous about it**. | Bundan hayajonlanmang. |

## 2. feel, get, look + nervous
= feel / get / look + nervous
Holat fe'llaridan keyin sifat keladi.

| Fe'l | Gap | Tarjima |
|---|---|---|
| **feel** | He **felt nervous** before the interview. | Suhbat oldidan u hayajonlandi. |
| **get** | I **get nervous** when I speak in class. | Darsda gapirganda hayajonlanib qolaman. |
| **look** | You **look nervous**. | Hayajonda ko'rinasiz. |

## 3. make + kim + nervous
= make + [kim] + nervous

| Gap | Tarjima |
|---|---|
| Exams **make me nervous**. | Imtihonlar meni hayajonga soladi. |
| Dogs **make her nervous**. | Itlar uni xavotirga soladi. |

## 4. a nervous + ot
= a nervous + [smile / laugh / look]

| Gap | Tarjima |
|---|---|
| She gave a **nervous smile**. | U hayajon bilan jilmaydi. |
| He had a **nervous look** on his face. | Uning yuzida xavotir bor edi. |

## Suhbatda
A: Are you ready for the interview? | Suhbatga tayyormisiz?
B: Yes, but I am a little nervous. | Ha, lekin biroz hayajondaman.

## Ko'p uchraydigan xatolar
| ❌ Xato | ✓ To'g'ri | Nega |
|---|---|---|
| nervous from the exam | nervous **about** the exam | predlog about |
| My boss is nervous at me. | My boss is **angry** with me. | jahl uchun angry |
| I feel nervously. | I feel **nervous**. | feel dan keyin sifat |

? Men imtihon oldidan hayajonlanaman. = I get nervous before exams.
? U gapirishdan hayajonlanyapti. = He is nervous about speaking.
````
