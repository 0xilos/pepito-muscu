#!/usr/bin/env python3
"""Fabrique android/assets/index.html à partir de web/index.html.

La version web (lien Claude) se synchronise avec le compte Claude.
La version Android remplace ça par un compte email + mot de passe Firebase,
embarque le SDK Firebase (android/assets/fb/) et vibre via le pont natif.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'web', 'index.html')
DST = os.path.join(ROOT, 'android', 'assets', 'index.html')

FIREBASE_CONFIG = ('{apiKey:"AIzaSyBzY75Jlw46uZbkL89cZbj3Ggh250YFvhI",'
                   'authDomain:"pepito-muscu.firebaseapp.com",projectId:"pepito-muscu",'
                   'storageBucket:"pepito-muscu.firebasestorage.app",'
                   'messagingSenderId:"1003965184808",'
                   'appId:"1:1003965184808:web:41844c5d331cc2ef08ee1d"}')

h = open(SRC, encoding='utf-8').read()


def R(a, b):
    global h
    if a not in h:
        sys.exit('Texte introuvable dans web/index.html : ' + a[:90])
    h = h.replace(a, b, 1)


# SDK Firebase embarqué (fonctionne hors ligne)
R('<div id="ac" hidden></div>\n\n<script>',
  '<div id="ac" hidden></div>\n'
  '<script src="fb/firebase-app-compat.js"></script>\n'
  '<script src="fb/firebase-auth-compat.js"></script>\n'
  '<script src="fb/firebase-firestore-compat.js"></script>\n\n<script>')

# carte « Compte » dans les réglages
R("""<div class="card"><b>Sauvegarde</b><small>${col?'Tes données sont enregistrées dans ton compte Claude : tu les retrouves sur ton téléphone et ton ordinateur.':'Tes données sont enregistrées sur cet appareil. Ouvre l\\'appli connecté à ton compte Claude pour les synchroniser entre appareils.'}</small></div>""",
  "${acctCard()}")

# vibration native
R("try{navigator.vibrate&&navigator.vibrate([250,120,250])}catch(e){}",
  "try{if(window.AndroidApp)AndroidApp.vibrate(250);else navigator.vibrate&&navigator.vibrate([250,120,250])}catch(e){}")

# erreurs Firestore qui coupent la synchro
R("if(e&&(e.code==='invalid_argument'||",
  "if(e&&(e.code==='permission-denied'||e.code==='unauthenticated'||e.code==='invalid_argument'||")

# encadré « connecte-toi » sur l'écran d'accueil
old = "  h+=`<button class=\"btn ghost full\" data-act=\"start\">+ Séance libre (sans programme)</button>`;"
R(old, "  if(FIREBASE_CONFIG&&fbReady&&!fbUser)h=`<div class=\"card\" style=\"border-color:var(--acc)\"><b>☁️ Ne perds jamais tes données</b><small>Connecte-toi pour tout sauvegarder dans le cloud automatiquement.</small><button class=\"btn full\" data-act=\"settings\" style=\"margin-top:10px\">Me connecter</button></div>`+h;\n" + old)

CLOUD = r"""
/* ---------- compte + cloud (Firebase) ---------- */
const FIREBASE_CONFIG=__CONFIG__;
let fbAuth=null,fbUser=null,fbReady=false,cloudTry=0;
function initCloud(){
  if(!FIREBASE_CONFIG||!window.firebase){setSync('local');return}
  try{
    firebase.initializeApp(FIREBASE_CONFIG);
    fbAuth=firebase.auth();
    fbAuth.onAuthStateChanged(u=>{
      const changed=(fbUser&&fbUser.uid)!==(u&&u.uid)||!fbReady;
      fbUser=u;fbReady=true;
      if(!changed)return;
      if(u)startCloudSync(u);else{col=null;setSync('local')}
      if(!$('#modal').hidden&&$('#acct'))openSettings();
      if(!(S.active&&tab==='seance'))render();
    });
  }catch(e){setSync('local')}
}
async function startCloudSync(u){
  const t=++cloudTry;
  try{
    setSync('saving');
    const c=firebase.firestore().collection('users').doc(u.uid).collection('docs');
    const snap=await c.get();
    if(t!==cloudTry||fbUser!==u)return;
    const remote={};snap.docs.forEach(d=>{remote[d.id]=d.data()});
    const keys=new Set([...Object.keys(remote),...Object.keys(TS),'programs']);
    S.sessions.forEach(s=>keys.add(monthKey(s.date)));
    let changed=false;
    for(const k of keys){
      const r=remote[k],lt=TS[k]||0;
      if(r&&(r.updatedAt||0)>=lt){applyRemote(k,r);TS[k]=r.updatedAt||0;changed=true}
      else dirty.add(k);
    }
    col=c;saveLocal();
    if(changed&&!(S.active&&tab==='seance'&&document.activeElement&&document.activeElement.tagName==='INPUT'))render();
    if(dirty.size){setSync('saving');flush()}else setSync('ok');
  }catch(e){
    if(t!==cloudTry)return;
    setSync('err');setTimeout(()=>{if(fbUser===u&&!col)startCloudSync(u)},15000);
  }
}
window.addEventListener('online',()=>{if(fbUser&&!col)startCloudSync(fbUser);else if(col&&dirty.size)flush()});
function acctCard(){
  if(!FIREBASE_CONFIG)return `<div class="card"><b>Sauvegarde</b><small>Tes données sont enregistrées sur ce téléphone. Pense à copier une sauvegarde de temps en temps.</small></div>`;
  if(fbUser)return `<div class="card" id="acct"><b>☁️ Compte</b><small>Connecté : <b style="color:var(--txt)">${esc(fbUser.email)}</b><br>Tout est sauvegardé dans le cloud automatiquement. Sur un autre téléphone, connecte-toi avec ce compte pour tout retrouver.</small><button class="btn ghost full" data-act="logout" style="margin-top:10px">Se déconnecter</button></div>`;
  return `<div class="card" id="acct"><b>☁️ Compte cloud</b><small>Connecte-toi pour sauvegarder tes programmes et séances en ligne. Tes données actuelles seront envoyées dans ton compte.</small>
    <input id="em" type="email" placeholder="Email" autocomplete="email" style="margin-top:10px">
    <input id="pw" type="password" placeholder="Mot de passe (6 caractères minimum)" autocomplete="current-password" style="margin-top:8px">
    <div id="autherr" style="color:var(--red);font-size:14px;margin-top:8px"></div>
    <button class="btn full" data-act="login">Se connecter</button><button class="btn ghost full" data-act="signup">Créer un compte</button>
    <div style="text-align:center"><button class="link" data-act="resetpw">Mot de passe oublié ?</button></div></div>`;
}
function authMsg(e){
  return({'auth/invalid-email':'Adresse email invalide.','auth/user-not-found':'Aucun compte avec cet email. Appuie sur « Créer un compte ».','auth/wrong-password':'Mot de passe incorrect.','auth/invalid-credential':'Email ou mot de passe incorrect.','auth/invalid-login-credentials':'Email ou mot de passe incorrect.','auth/email-already-in-use':'Un compte existe déjà avec cet email : appuie sur « Se connecter ».','auth/weak-password':'Mot de passe trop court (6 caractères minimum).','auth/missing-password':'Entre ton mot de passe.','auth/network-request-failed':'Pas de connexion internet. Réessaie quand tu as du réseau.','auth/too-many-requests':'Trop d\'essais. Attends quelques minutes.'})[e&&e.code]||('Erreur : '+((e&&e.message)||e));
}
async function doAuth(kind,btn){
  const em=$('#em').value.trim(),pw=$('#pw').value,err=$('#autherr');
  err.style.color='var(--red)';err.textContent='';
  if(!em){err.textContent='Entre ton email.';return}
  if(kind!=='reset'&&!pw){err.textContent='Entre ton mot de passe.';return}
  const label=btn.textContent;btn.disabled=true;btn.textContent='…';
  try{
    if(kind==='login')await fbAuth.signInWithEmailAndPassword(em,pw);
    else if(kind==='signup')await fbAuth.createUserWithEmailAndPassword(em,pw);
    else{await fbAuth.sendPasswordResetEmail(em);err.style.color='var(--ok)';err.textContent='Email envoyé : regarde ta boîte mail (et les spams).'}
  }catch(e){err.textContent=authMsg(e)}
  finally{if(document.body.contains(btn)){btn.disabled=false;btn.textContent=label}}
}
document.addEventListener('click',e=>{
  const t=e.target.closest('[data-act]');if(!t)return;
  const A=t.dataset.act;
  if(A==='login')doAuth('login',t);
  else if(A==='signup')doAuth('signup',t);
  else if(A==='resetpw')doAuth('reset',t);
  else if(A==='logout')ask('Se déconnecter ? Tes données restent sur ce téléphone mais ne seront plus sauvegardées dans le cloud.',[['Se déconnecter',()=>fbAuth.signOut(),'danger'],['Annuler',null]]);
});
""".replace('__CONFIG__', FIREBASE_CONFIG)

# bandeau « nouvelle version disponible » (vérifie la dernière Release GitHub au démarrage)
UPDATE = r"""
/* ---------- nouvelle version disponible ---------- */
(function(){
  const REPO='0xilos/pepito-muscu',APK='PepitoMuscu.apk';
  const cur=(window.AndroidApp&&AndroidApp.version)?AndroidApp.version():null;
  if(!cur)return;
  const plusRecent=(a,b)=>{const x=a.split('.').map(Number),y=String(b).split('.').map(Number);for(let i=0;i<Math.max(x.length,y.length);i++){const d=(x[i]||0)-(y[i]||0);if(d)return d>0}return false};
  const e=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  let derniere=0;
  function afficher(v,notes,url){
    if(document.getElementById('maj'))return;
    const st=document.createElement('style');
    st.textContent='#maj{position:fixed;left:10px;right:10px;top:calc(10px + env(safe-area-inset-top));z-index:99999;background:#161314;color:#f2ebe1;border:1px solid #e3262b;border-radius:16px;padding:14px 16px;box-shadow:0 12px 40px rgba(0,0,0,.55);font:15px/1.4 system-ui,sans-serif}#maj b{display:block;font-size:16px}#maj small{display:block;opacity:.75;margin-top:3px}#maj .r{display:flex;gap:8px;margin-top:12px}#maj button{flex:1;min-height:44px;border-radius:12px;font:600 15px system-ui,sans-serif;cursor:pointer;border:1px solid #e3262b;background:transparent;color:inherit}#maj button.go{background:#e3262b;color:#fff}';
    document.head.appendChild(st);
    const d=document.createElement('div');d.id='maj';d.setAttribute('role','status');
    d.innerHTML='<b>Nouvelle version '+e(v)+' disponible</b><small>'+e(notes||'Une mise à jour est prête à être installée.')+'</small><div class="r"><button class="go" data-maj="go">Mettre à jour</button><button data-maj="no">Plus tard</button></div>';
    d.addEventListener('click',ev=>{
      const b=ev.target.closest('[data-maj]');if(!b)return;
      if(b.dataset.maj==='no'){d.remove();return}
      d.querySelector('small').textContent='Le téléchargement démarre. Quand il est fini, ouvre '+APK+' puis appuie sur Installer : tes données restent.';
      b.textContent='Téléchargement lancé';b.disabled=true;
      AndroidApp.openUrl(url);
    });
    document.body.appendChild(d);
  }
  function verifier(){
    if(Date.now()-derniere<30*60*1000)return;
    derniere=Date.now();
    fetch('https://api.github.com/repos/'+REPO+'/releases/latest',{headers:{Accept:'application/vnd.github+json'}})
      .then(r=>r.ok?r.json():null).then(rel=>{
        if(!rel)return;
        const v=String(rel.tag_name||'').replace(/^v/i,'');
        if(!/^\d+(\.\d+)*$/.test(v)||!plusRecent(v,cur))return;
        const as=rel.assets||[],a=as.find(x=>x.name===APK)||as.find(x=>/\.apk$/i.test(x.name));
        const url=a?a.browser_download_url:'https://github.com/'+REPO+'/releases/latest/download/'+APK;
        afficher(v,String(rel.body||'').split('\n')[0].slice(0,140),url);
      }).catch(()=>{});
  }
  verifier();
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)verifier()});
})();
"""

R("\nrender();\ninitRemote();", CLOUD + "\nrender();\ninitCloud();" + UPDATE)

os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, 'w', encoding='utf-8').write(h)
print('android/assets/index.html généré')
