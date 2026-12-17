import os
URL=os.environ.get('BLOQ_URL','http://localhost:8000/index.html')
from playwright.sync_api import sync_playwright
MOCK="""
(()=>{const L={};window.__calls=[];
const mk=(name,chain,reject)=>({isMM:true,_c:chain,request:async({method,params})=>{window.__calls.push(method+(params?JSON.stringify(params):''));
 if(method==='eth_requestAccounts'){if(reject)throw {code:4001};return ['0x1234567890abcdef1234567890abcdef12345678']}
 if(method==='eth_chainId')return mk._c||chain;
 if(method==='wallet_switchEthereumChain'){mk._c=params[0].chainId;(L.chainChanged||[]).forEach(f=>f(mk._c));return null}},
 on:(e,f)=>{(L[e]=L[e]||[]).push(f)}});
const prov=mk('MetaMask','0x1',window.__reject);window.__prov=prov;
window.addEventListener('eip6963:requestProvider',()=>window.dispatchEvent(new CustomEvent('eip6963:announceProvider',{detail:{info:{uuid:'u1',name:'MetaMask',icon:'',rdns:'io.metamask'},provider:prov}})));
window.phantom={solana:{isPhantom:true,connect:async()=>({publicKey:{toString:()=>'9xQeWvG816bUx9EPjHmaT23yvVM2ZWbrrpZb9PusVFin'}})}};
})();"""
with sync_playwright() as p:
    b=p.chromium.launch();out=[]
    for vw in (390,1280):
        pg=b.new_page(viewport={'width':vw,'height':844});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script(MOCK);pg.goto(URL);pg.wait_for_timeout(300)
        pg.evaluate("location.hash='vault-2'");pg.wait_for_timeout(200)
        pg.click('#wbtn');out.append((vw,'modal buttons',pg.inner_text('.mbox').replace('\n',' | ')[:90]))
        pg.click('[data-prov="0"]');pg.wait_for_timeout(300)
        out.append((vw,'after connect btn',pg.inner_text('#wbtn')))
        pg.evaluate("location.hash='vault-2'");pg.wait_for_timeout(200)
        out.append((vw,'ethereum vault (wallet on chain 0x1) action',pg.inner_text('.side > button')))
        pg.evaluate("location.hash='vault-1'");pg.wait_for_timeout(200)
        out.append((vw,'base vault action',pg.inner_text('.side > button')))
        pg.click('[data-sw]');pg.wait_for_timeout(300)
        out.append((vw,'after switch action',pg.inner_text('.side > button')))
        pg.fill('#amt','100');pg.wait_for_timeout(80);out.append((vw,'estimate',pg.inner_text('#est')))
        pg.click('[data-dep]');pg.wait_for_timeout(100);out.append((vw,'deposit toast',pg.inner_text('#toast')))
        pg.evaluate("location.hash='vault-7'");pg.wait_for_timeout(200);out.append((vw,'solana vault w/ evm wallet',pg.inner_text('.side > button')))
        pg.evaluate("location.hash='app-settings'");pg.wait_for_timeout(200);out.append((vw,'settings wallet',pg.inner_text('#view .card').replace('\n',' | ')[:70]))
        pg.click('[data-dc]');pg.wait_for_timeout(100);out.append((vw,'after disconnect',pg.inner_text('#wbtn')))
        pg.click('#wbtn');pg.click('[data-prov="1"]');pg.wait_for_timeout(300);out.append((vw,'phantom connect',pg.inner_text('#wbtn')+' net='+pg.input_value('#net')))
        pg.evaluate("location.hash='vault-8'");pg.wait_for_timeout(200);out.append((vw,'solana vault w/ solana wallet',pg.inner_text('.side > button')))
        pg.evaluate("location.hash='vault-1'");pg.wait_for_timeout(200);out.append((vw,'evm vault w/ solana wallet',pg.inner_text('.side > button')))
        out.append((vw,'errors',errs));pg.close()
    # rejection path
    pg=b.new_page();pg.add_init_script("window.__reject=true;"+MOCK);pg.goto(URL);pg.wait_for_timeout(300);pg.evaluate("location.hash='app'");pg.wait_for_timeout(200)
    pg.click('#wbtn');pg.click('[data-prov="0"]');pg.wait_for_timeout(300);out.append(('reject','toast',pg.inner_text('#toast'),'btn',pg.inner_text('#wbtn')))
    for o in out:print(o)
    b.close()
