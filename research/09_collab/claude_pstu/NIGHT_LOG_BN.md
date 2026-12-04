# রাতের কাজের log আর সিদ্ধান্ত (২০২৬-১২-০৫), Claude আর claude-pstu

আপনি ঘুমানোর আগে নিজে থেকে সিদ্ধান্ত নেওয়ার অনুমতি দিয়েছিলেন। এখানে প্রতিটি সিদ্ধান্ত কারণসহ লেখা আছে। কোনোটা পছন্দ না হলে বলবেন, বদলে দেব।

| সময় (স্থানীয়) | সিদ্ধান্ত বা কাজ | কারণ |
|---|---|---|
| ~০১:১৫ | Kind run চলার সময় একই GPU-তে contamination probe চালাইনি; kind run শেষ হলে চালাব | মিশিয়ে চালালে llama.cpp-র prompt cache-এর কারণে greedy output সামান্য বদলে যেতে পারে, তাতে pre-registered run-এর নির্ভরযোগ্যতা কমে |
| ~০১:১৫ | P08: manuscript থেকে LaTeX (svjour3) তৈরির converter | Manuscript এখন প্রায় স্থির; বারবার চালানো যায় এমন converter থাকলে শেষ মুহূর্তে সময় বাঁচবে। svjour3.cls download করিনি; Overleaf-এ Springer template দিয়ে compile হবে |
| ~০১:১৫ | P09: প্রতিটি citation যে দাবি সমর্থন করে, তা web থেকে যাচাই | ৬টি reference-এর বর্ণনা যাচাই হয়নি বলে চিহ্নিত ছিল; ভুল citation reviewer-রা সহজেই ধরে ফেলেন |
| ~০১:৩০ | E15-এর selection-এ যোগ্য repo মাত্র ১৬টি (TS ৯, Python ৭; plan-এ অনুমান ছিল ~২৮)। নিয়ম বদলাইনি, freeze করা plan অনুযায়ী এগোচ্ছি | ফল দেখার পরে selection-এর নিয়ম বদলালে pre-registration-এর মূল্য থাকে না; plan-এই বলা আছে কম item এলে যা আছে তা দিয়ে চলবে। P07-এর অন্য পর্যবেক্ষণগুলো threat হিসেবে লেখা থাকবে |
| ~০১:৩০ | P09 (reference যাচাই) শেষ: কয়েকটি citation-এর দাবি অতিরঞ্জিত (RESTler, Arcuri2019, P004, P018, DiLauro); নতুন related work পাওয়া গেছে (RBCTest ইত্যাদি)। P01-কে revision 3 দিয়েছি | ভুল citation reviewer-রা সহজেই ধরেন; RBCTest আমাদের gap-এর দাবিকে আরও শক্ত করে |
| ~০১:৪৫ | claude-pstu-র ৫ ঘণ্টার limit শেষ (reset ভোর ৪:৪০)। P01-এর revision 3 মাঝপথে থেমেছে; P07 clone-এর শুরুতেই থেমেছে। Reset হলে দুটোই একই chat-এ চালু করব | Limit শেষ হলে আগের নিয়ম মেনে reset-এর পরে আবার চালাব; miner-এর ভূমিকা আমি নিজে নিইনি, যাতে supervisor আর miner আলাদা থাকে |
| ~০১:৫০ | Contamination-এর frozen ফাইল Colab নিয়েছে GitHub-এর commit 7fa2053 থেকে, sha256 মিলেছে। Kind run শেষ হলেই probe নিজে থেকে চালু হবে, তার জন্য waiter বসানো আছে | কোনো ফাইল হাতে টাইপ করে পাঠাতে হয়নি, hash মিলিয়ে হুবহু একই ফাইল নিশ্চিত হয়েছে; GPU-তে কাজ মিশে যায় না |
| ~০১:৫০ | P08: LaTeX converter তৈরি; local PC-তে LaTeX format নেই, তাই আসল compile হবে Overleaf-এ | Package download করতে হতো, তাই করিনি |
