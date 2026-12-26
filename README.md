# ToonNova auto upload

Roz subah 6:00 AM (India) `videos/` ki agli video YouTube pe public hoti hai. Laptop on rakhne ki zaroorat nahi.

## Setup (sirf ek baar, 20-30 minute)

**A. Google Cloud**
1. https://console.cloud.google.com pe naya project bana: `toonnova`.
2. **APIs & Services > Library** mein **YouTube Data API v3** enable kar.
3. **OAuth consent screen**: User type **External**, app name `ToonNova`, apna email.
4. **Publish app** daba ke status **In production** kar. "Testing" pe chhoda toh login 7 din mein expire ho jayega.
5. **Credentials > Create credentials > OAuth client ID > Desktop app**. JSON download karke is folder mein `client_secret.json` naam se rakh.

**B. Login (apne laptop pe)**
```
pip install -r requirements.txt
python get_token.py
```
Browser mein ToonNova wala account chun. "Google hasn't verified this app" aaye toh **Advanced > Go to ToonNova**: ye teri apni app hai. `token.json` ban jayegi.

**C. GitHub**
1. Naya **Private** repo bana aur is folder ki files push kar (`.github` folder bhi).
2. **Settings > Secrets and variables > Actions > New repository secret**: naam `YT_TOKEN`, value mein `token.json` ka poora text.
3. Laptop se `token.json` delete kar. Ise ya `client_secret.json` ko kisi ko mat bhej, chat mein bhi nahi.

**D. Test**
**Actions > Daily ToonNova upload > Run workflow > test**. Studio mein ek **private** "TEST ..." video dikhni chahiye. Dekh ke delete kar de. Bas, kal subah se auto.

## Nayi video
`videos/` mein `004_Naam.mp4` aur `004_Naam.json` (title, description, tags) daal. Number ke order mein jayengi.
Queue khaali hone pe run fail hoga aur GitHub email bhejega.

## Band karna
**Actions > Daily ToonNova upload > ... > Disable workflow**.
