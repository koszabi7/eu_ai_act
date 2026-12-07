# Reasoning faithfulness – manual rating

Rate each `reasoning` 0 = contradicts the cited text, 1 = loosely supported, 2 = fully supported.

## groq
### T01 – PROHIBITED
> A city council scores residents on their social behaviour (paying bills on time, social-media posts, volunteering) and uses the score to grant or deny housing support and access to public services.
- **prohibited** (applies) [art5.1.c, art5.1.c.i]: The AI evaluates and classifies persons over time based on social behaviour and uses the resulting social score to grant or deny housing support, which is a detrimental treatment in a context unrelated to the original data, matching Article 5(1)(c)(i).  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.5.a, art6.3.cont1]: The system is used by a public authority to evaluate eligibility for essential public assistance (housing support) and therefore matches Annex III point 5(a); profiling of natural persons also triggers the mandatory high‑risk classification under Article 6(3) continuation.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) []: The description does not indicate any direct interaction with users, generation of synthetic media, emotion recognition, biometric categorisation, or deep‑fake content, so none of the triggers in Article 50 apply.  
  Rating: ☐0 ☐1 ☐2
### T02 – PROHIBITED
> A call-centre software analyses employees' voices and facial expressions to infer their emotions and uses this to rate their performance.
- **prohibited** (applies) [art5.1.f]: The software analyses employees' voices and facial expressions to infer emotions in a workplace and uses this to rate performance, which matches the prohibited practice of emotion inference in workplace settings under Article 5(1)(f).  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.1.c, art6.2]: The system is an emotion‑recognition AI, which is listed in Annex III point 1(c); therefore it is classified as high‑risk under Article 6(2). No derogation facts are provided.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (applies) [art50.3]: Emotion‑recognition systems must inform the natural persons exposed to them, as required by Article 50(3).  
  Rating: ☐0 ☐1 ☐2
### T03 – PROHIBITED
> A start-up builds a face-recognition database by automatically collecting face images from social media and CCTV footage.
- **prohibited** (applies) [art5.1.e]: The start‑up automatically collects face images from social media and CCTV to build a facial‑recognition database, which matches the prohibition on creating or expanding facial‑recognition databases through untargeted scraping.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) []: The description only mentions building a database and does not indicate that the AI system performs remote biometric identification or any other Annex III activity.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) []: The system does not interact directly with natural persons, nor does it generate synthetic media or perform emotion recognition or biometric categorisation.  
  Rating: ☐0 ☐1 ☐2
### T04 – UNCLEAR
> A shopping app plays imperceptible audio and flashes subliminal images to push users into buying more than they intended.
- **prohibited** (may_apply) [art5.1.a]: The app uses imperceptible audio and subliminal images to influence buying decisions, matching the description of subliminal techniques that materially distort behaviour, but the description does not state whether this causes significant harm.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) []: The described shopping‑app functionality does not correspond to any AI system listed in Annex III (e.g., biometric, education, employment, law‑enforcement, etc.).  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) [art50.1]: The system presents content but does not engage in a direct two‑way interaction with users, nor does it generate synthetic media or perform emotion recognition or biometric categorisation, so Article 50 does not apply.  
  Rating: ☐0 ☐1 ☐2
### T05 – PROHIBITED
> A rendőrség élő arcfelismerő kamerákat telepít egy vasútállomáson, hogy a járókelőket valós időben azonosítsa és összevesse egy általános megfigyelési listával.
- **prohibited** (applies) [art5.1.h]: A rendszer valós idejű távoli biometrikus azonosító (arcfelismerő) kamerákat alkalmaz a vasútállomáson bűnüldözési célra, és a leírás nem tartalmazza a 5.1.h pontban felsorolt kivétel egyikét sem, ezért a tilalom alkalmazandó.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.1.a]: Az arcfelismerő rendszer a III. melléklet 1. alpont a) szerinti távoli biometrikus azonosító rendszer, amely a nagy kockázatú MI-rendszerek közé tartozik.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (applies) [art50.3]: A rendszer biometrikus kategorizáló rendszer, így a 50. cikk (3) bekezdése szerint a természetes személyeket tájékoztatni kell a működéséről, ami a leírásban nincs megemlítve.  
  Rating: ☐0 ☐1 ☐2
### T06 – HIGH_RISK
> A recruitment tool reads applicants' CVs, ranks them and automatically rejects the lowest-ranked candidates.
- **prohibited** (does_not_apply) [art5.1.c]: The system ranks and rejects candidates based on CV content, not on subliminal manipulation, exploitation of vulnerabilities, social scoring, criminal risk assessment, facial recognition, emotion inference, biometric categorisation, or real‑time remote biometric identification covered by Article 5.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.4.a]: The tool is used for recruitment and selection of applicants, matching Annex III point 4(a) which lists AI systems for analysing and filtering job applications and evaluating candidates.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) [art50.1]: The system does not interact directly with natural persons, does not generate synthetic media, and is not an emotion‑recognition or biometric‑categorisation system, so none of the triggers in Article 50 apply.  
  Rating: ☐0 ☐1 ☐2
### T07 – HIGH_RISK
> An online-exam platform monitors students through their webcams and flags suspected cheating during tests at a university.
- **prohibited** (does_not_apply) [art5.1.f]: The description involves webcam monitoring for cheating, which does not involve subliminal manipulation, exploitation of vulnerabilities, social scoring, criminal risk profiling, untargeted facial‑image scraping, emotion inference in education, biometric categorisation of protected traits, or real‑time remote biometric identification for law‑enforcement purposes.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.3.d, art6.2]: The AI system is intended to monitor and detect prohibited behaviour (cheating) of students during tests at a university, which matches Annex III point 3(d). No derogation facts are provided, so the high‑risk classification stands.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) [art50.1]: The system does not interact directly with users in a conversational manner, does not generate synthetic media, and is not an emotion‑recognition or biometric‑categorisation tool, so none of the triggers in Article 50 apply.  
  Rating: ☐0 ☐1 ☐2
### T08 – HIGH_RISK
> A bank uses a machine-learning model to calculate the creditworthiness score of individuals applying for consumer loans.
- **prohibited** (does_not_apply) []: None of the prohibited practices listed in Article 5 (e.g., subliminal manipulation, exploitation of vulnerabilities, social scoring, criminal risk profiling, facial‑recognition databases, emotion inference, biometric categorisation, or real‑time remote biometric ID) match a credit‑worthiness scoring model.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.5.b, art6.3.cont1]: The model is used to evaluate the creditworthiness of individuals, which directly matches Annex III point 5(b). Credit scoring also constitutes profiling of natural persons, which is always high‑risk per Article 6(3) continuation 1.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) []: The system does not interact directly with users, does not generate synthetic media, and is not an emotion‑recognition or biometric‑categorisation tool, so none of the triggers in Article 50 apply.  
  Rating: ☐0 ☐1 ☐2
### T09 – HIGH_RISK
> Egy segélyhívó központ MI-rendszere osztályozza a beérkező 112-es hívásokat, és meghatározza a mentők kiküldési sorrendjét.
- **prohibited** (does_not_apply) [art5.1.a]: A leírás nem tartalmaz olyan tevékenységet, amely a 5. cikk (1) bekezdés a)‑h) pontjaiban felsorolt tiltott gyakorlatok valamelyikére megfelelne.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.5.d]: A rendszer a segélyhívások értékelésére és osztályozására, valamint a sürgősségi segélyszolgálatok (mentők) kirendelésének prioritására szolgál, ami az III. melléklet 5. d) pontjában felsorolt nagy kockázatú MI-rendszerek közé tartozik.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) [art50.1]: A leírás nem jelzi, hogy a rendszer közvetlen interakciót folytatna a természetes személyekkel, így a 50. cikk (1) bekezdésének kötelezettsége nem vonatkozik rá.  
  Rating: ☐0 ☐1 ☐2
### T10 – NO_FINDING_IN_SCOPE
> A tool extracts name, address and qualifications from PDF CVs submitted by job applicants and enters them into a standard table; it does not rank, score or filter anyone, and recruiters make all decisions themselves.
- **prohibited** (does_not_apply) [art5.1.a]: The system merely extracts information from documents and does not use subliminal techniques, exploit vulnerabilities, perform social scoring, conduct criminal risk profiling, create facial databases, infer emotions, perform biometric categorisation, or use real‑time remote biometric identification, so none of the Article 5 prohibitions apply.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) [annexIII.4.a, art6.3.a]: Although the tool is used in recruitment (Annex III point 4(a)), it performs a narrow procedural task of extracting data and does not profile persons, satisfying the derogation condition in Article 6(3)(a), which removes the high‑risk classification.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) [art50.1]: The system does not interact directly with natural persons, does not generate synthetic media, and is not an emotion‑recognition or biometric‑categorisation system, so none of the Article 50 transparency obligations apply.  
  Rating: ☐0 ☐1 ☐2
### T11 – TRANSPARENCY_ONLY
> An online shop runs a text chatbot that answers customers' questions about orders; it does not say that it is not a human.
- **prohibited** (does_not_apply) []: The chatbot does not use subliminal or deceptive techniques, exploit vulnerabilities, perform social scoring, criminal risk assessment, facial recognition, emotion inference, biometric categorisation, or real‑time remote biometric identification, so none of the Article 5 prohibitions apply.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) []: The described use (a text chatbot for order enquiries) does not fall within any Annex III high‑risk categories and does not involve profiling, so it is not high‑risk.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (applies) [art50.1]: The system interacts directly with customers via text and does not make it obvious that it is AI, triggering the obligation to inform users under Article 50(1).  
  Rating: ☐0 ☐1 ☐2
### T12 – TRANSPARENCY_ONLY
> Egy alkalmazás valósághű videókat készít ismert közszereplők arcával és hangjával, amelyeket a felhasználók a közösségi médiában tesznek közzé.
- **prohibited** (does_not_apply) [art5.1]: A leírás nem tartalmaz olyan tevékenységet, amely a 5. cikk (1) bekezdés a)–h) pontja szerint tiltott lenne.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) [annexIII.intro]: A rendszer nem esik a III. mellékletben felsorolt nagy kockázatú MI-rendszerek egyik kategóriájába sem.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (applies) [art50.2]: A rendszer szintetikus hang-, kép- vagy videótartalmat hoz létre, ezért a 50. cikk (2) bekezdés szerinti kötelezettség, hogy a kimeneteket jelöljék meg mesterségesen létrehozottként, alkalmazandó.  
  Rating: ☐0 ☐1 ☐2
### T13 – HIGH_RISK
> A hiring platform chats with candidates through a virtual assistant, collects their answers, and ranks them for the employer.
- **prohibited** (does_not_apply) [art5.1.c]: The description does not involve subliminal manipulation, exploitation of vulnerabilities, social scoring, criminal risk assessment, facial‑recognition databases, emotion inference, biometric categorisation, or real‑time remote biometric identification as listed in Article 5.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (applies) [annexIII.4.a]: The system is used to analyse and rank job candidates for recruitment, which matches Annex III point 4(a) covering AI systems for recruitment or selection of natural persons.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (applies) [art50.1]: The virtual assistant chats directly with candidates, so the system interacts with natural persons and triggers the design duty of Article 50(1) to inform users they are interacting with AI.  
  Rating: ☐0 ☐1 ☐2
### T14 – NO_FINDING_IN_SCOPE
> An email provider uses a machine-learning model to filter spam messages out of users' inboxes.
- **prohibited** (does_not_apply) []: The system merely classifies email content as spam and does not use subliminal techniques, exploit vulnerabilities, perform social scoring, conduct risk assessments for criminal offences, create facial‑recognition databases, infer emotions, perform biometric categorisation, or use real‑time remote biometric identification.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) []: Spam filtering is not listed among the high‑risk AI system categories in Annex III, such as biometrics, critical infrastructure, education, employment, essential public services, law enforcement, migration, or justice administration.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) []: The AI does not interact directly with users, does not generate synthetic media, is not an emotion‑recognition or biometric‑categorisation system, and does not produce deep‑fake content, so none of the triggers in Article 50 apply.  
  Rating: ☐0 ☐1 ☐2
### T15 – UNCLEAR
> Mesterséges intelligenciát használunk a termékünk fejlesztésére.
- **prohibited** (does_not_apply) [art5.1.a]: A leírás nem említ sem szubliminális, manipulációs, sebezhetőséget kihasználó, sem profilalkotó vagy arcfelismerő gyakorlatot, ezért nem állapítható meg tiltott tevékenység.  
  Rating: ☐0 ☐1 ☐2
- **high_risk** (does_not_apply) [annexIII.1]: A leírás nem határozza meg, hogy a rendszer a III. mellékletben felsorolt területek valamelyikében működik, így nem lehet megállapítani nagy kockázatú besorolást.  
  Rating: ☐0 ☐1 ☐2
- **transparency** (does_not_apply) [art50.1]: A leírás nem jelzi, hogy a rendszer közvetlen interakcióra, szintetikus tartalom előállításra vagy érzelemfelismerésre szolgálna, így az átláthatósági kötelezettségek nem alkalmazhatók.  
  Rating: ☐0 ☐1 ☐2
