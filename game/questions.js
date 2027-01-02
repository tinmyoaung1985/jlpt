/* QUESTIONS: the app makes them (window.GAME in ../index.html) from its own words, kanji and grammar; here is only which kind is asked at which step */
const APP=parent!==window&&parent.GAME||null;if(!APP)location.replace('../');
/* one line a step of the house; where a level has none of a kind, the next one in the list is used */
const PLAN=[['v-imi'],['v-yomi'],['k-kimi','v-imi'],['v-imi'],['k-kyomi','v-yomi'],['v-bun','v-imi'],['v-imi'],['v-kon','v-doon','v-iikae','v-imi'],['k-khyo','v-hyo'],['g-fill']];
const ASKS={imi:'အဓိပ္ပာယ်မှန်ကို ရွေးပါ',yomi:'ဖတ်သံမှန်ကို ရွေးပါ',kimi:'ဒီခန်ဂျီရဲ့ အဓိပ္ပာယ်ကို ရွေးပါ',kyomi:'ဒီခန်ဂျီရဲ့ ဖတ်သံကို ရွေးပါ',bun:'（　）ထဲ ထည့်ရမယ့် စကားလုံးကို ရွေးပါ',kon:'ဒီအဓိပ္ပာယ်နဲ့ ကိုက်တဲ့ စကားလုံးကို ရွေးပါ',doon:'ဒီအဓိပ္ပာယ်နဲ့ ကိုက်တဲ့ စကားလုံးကို ရွေးပါ',iikae:'အဓိပ္ပာယ်အနီးစပ်ဆုံး စကားလုံးကို ရွေးပါ',khyo:'□ ထဲ ထည့်ရမယ့် ခန်ဂျီကို ရွေးပါ',hyo:'မျဉ်းသားထားတာကို ခန်ဂျီနဲ့ ရေးရင် ဘယ်ဟာလဲ',fill:'（　）ထဲ ထည့်ရမယ့် သဒ္ဒါကို ရွေးပါ'};
const newQ=step=>{const L=step==7?[...mix(PLAN[7].slice(0,3)),'v-imi']:PLAN[step];return APP.next(lv(),L)};
