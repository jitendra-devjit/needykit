# Needykit

Zaroorat ke tools, skills, plugins aur repos, ek jagah.

Kaam ki reels ek chat me bhejo. Agent unme se tools, GitHub repos aur resources nikaalta hai, research karta hai aur ek searchable dashboard banata hai. Phir kisi bhi project me poochho: "iske liye best free tool kaunsa hai?"

**Live dashboard:** https://jitendra-devjit.github.io/needykit/

## Teen agent

| Agent | Kya karta hai | Kaise bulayein |
|---|---|---|
| `setup-agent` | Pehli baar ka setup: account, chat, zaroori software | "setup karo" |
| `collector-agent` | Chat se nayi reels padhta hai (ek baar me 20 tak), research karke kaam ki cheez dashboard me daalta hai | "collector-agent se nayi reels dashboard me daalo" |
| `project-helper` | Saved tools me se best deta hai: kya hai, kya karta hai, kaise use karein | "project-helper se pucho: subtitles ke liye tool" |

## Ek common dashboard
Sab ka collection `shared/reels/` folder me hai (har reel ki ek file). Jo bhi project clone karta hai, use ab tak ki saari reels milti hain aur wo **aage** jodta hai.

**Sirf dekhna hai** (Python chahiye, Claude plan nahi):
```bash
git clone https://github.com/jitendra-devjit/needykit.git
cd needykit
python tools/reel.py --dashboard
```
Phir `data/dashboard.html` browser me kholo. Naya data lene ke liye: `git pull`, phir wahi command.

**Contribute karna hai:**
1. Neeche wala setup karo aur `collector-agent` chalao. Wo pehle `git pull` karta hai, to saved reels dobara nahi judti.
2. Claude ko likho: **"share karo"**. Wo dikhayega kya jayega aur haan bolne par push karega.
3. Push ka haq sirf collaborators ko hai. Baaki log GitHub par **fork** karke pull request bhejein.

`shared/` public hai. Usme reel ka link, saar aur tools jaate hain; caption, screen ka text aur bhejne wale ka naam **nahi** jata.

## Apna setup chahiye

### Chahiye
- Claude ka **paid plan** ya API, aur [Claude Code](https://claude.com/claude-code)
- Chrome + Claude in Chrome extension (usi Claude account se login)
- Python 3.10+, FFmpeg (`setup-agent` check karke command batayega)
- Do Instagram account:
  - **Main account:** jisse aap reels bhejte ho. Iska kuch kahin nahi daalna.
  - **Doosra (spare) account:** jisme reels aati hain. Sirf yahi Chrome me login rahega. Agar kuch warning aayi to main account bacha rahega.

### Steps
1. Code lo:
   ```bash
   git clone https://github.com/jitendra-devjit/needykit.git
   cd needykit
   claude --chrome
   ```
2. Likho: **setup karo**. Agent do cheez poochega:
   - reels wale (spare) account ka username
   - reels kahan se aayengi: aapke main account ka username, ya group ka naam

   Ye `config.json` file me likha jata hai. **Password kabhi nahi poocha jata, kahin mat likho.** Instagram me aap khud Chrome me login karte ho.
3. Ek reel apne spare account ko bhejo.
4. Likho: **"collector-agent se nayi reels dashboard me daalo"**, phir `data/dashboard.html` kholo.

## Doston ka group
Sab milkar ek group me reels bhejo, ek banda collect kare:
1. **Collector** koi bhi ban sakta hai (ek ya zyada). Uske laptop par setup aur paid plan chahiye.
2. Collector apna spare account group me add karta hai.
3. `config.json` ki `chats` list me group ka exact naam likhta hai:
   ```json
   { "account": "spare_account", "chats": ["Group Ka Naam"], "maxReels": 20 }
   ```
4. Sab dost group me reels bhejte hain, collector `collector-agent` chalata hai. Dashboard me dikhta hai ki kis ne bheji.
5. Collector "share karo" bolta hai. Baaki `git pull` karke naya dashboard dekhte hain.

Group walon ko bata do ki wahan share hui reels collect hoti hain. Agent kisi ke chat message save nahi karta.

## Dhyan rakho
- `data/` aur `config.json` sirf aapke laptop par rehte hain. `shared/` public hai, `data/` ka backup khud lo.
- Instagram ko browser se padhna unke niyam ke khilaaf ho sakta hai, aur video `yt-dlp` se download hoti hai. Din me ek baar se zyada mat chalao; sirf personal use.
- Saved tools doosron ki reels se aate hain. Install karne se pehle repo, licence aur price khud dekh lo.
- Code MIT licence par hai.
