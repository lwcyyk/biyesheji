// A disposable browser for the private, locally provisioned acceptance realm only.
const {chromium}=require("playwright");
(async()=>{
 let data="";for await(const b of process.stdin)data+=b;
 const v=JSON.parse(data);
 const origin=new URL(v.url).origin;
 if (new URL(v.url).hostname!=="127.0.0.1"||!origin.startsWith("https://")||
     !/^https:\/\/127\.0\.0\.1:\d+$/.test(v.site))throw Error("bad fixture");
 const browser=await chromium.launch({channel:"chrome",headless:true,
   args:["--disable-background-networking","--no-proxy-server","--disable-sync","--ignore-certificate-errors-spki-list="+v.pin]});
 try{
 const ctx=await browser.newContext({serviceWorkers:'block'});
 await ctx.route('**/*',route=>{
    const u=new URL(route.request().url());
    return (u.origin===origin || (u.origin===v.site && u.pathname==='/cb'))?route.continue():route.abort()
 });
 const page=await ctx.newPage();page.setDefaultTimeout(16000);
 await page.goto(v.url,{waitUntil:"domcontentloaded"});
 const form=page.locator(v.kind==="oauth"?"#kc-form-login":"#projectLogin");
 let action=new URL(await form.getAttribute('action'),page.url());
 if(new URL(page.url()).origin!==origin||action.origin!==origin||
  (v.kind==="oauth"?!action.pathname.startsWith('/realms/credential-lab/login-actions/authenticate'):action.pathname!=='/login'))throw Error("unexpected origin");
 await form.locator('input[name=username]').fill(v.username);
 await form.locator('input[name=password]').fill(v.password);
 await Promise.all([page.waitForURL(u=>u.origin===v.site&&u.pathname===(v.kind==="oauth"?"/cb":"/logged-in"),{waitUntil:"domcontentloaded"}),form.locator('[type=submit]').click()]);
 if(v.kind==="oauth"){
    if((await page.locator('body').innerText()).trim()!=="OK")throw Error("callback failed");
    process.stdout.write(JSON.stringify({ok:true}));
 }else{
    const cookie=(await ctx.cookies(v.site)).find(t=>t.name==='project_session');
    if(!(cookie?.httpOnly&&cookie.secure))throw Error("test session");
    process.stdout.write(JSON.stringify({ok:true,session:cookie.value}));
 }
 }finally{await browser.close()}
})().catch(()=>{console.error("isolated test form did not complete");process.exitCode=1});