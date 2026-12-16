// Stock node-oidc-provider setup for a private ephemeral test fixture.
import { Provider } from 'oidc-provider';
import { readFileSync } from 'node:fs';
import https from 'node:https';
import { generateKeyPairSync } from 'node:crypto';
const {port,clients}=JSON.parse(readFileSync('clients.json','utf8'));
const jwk=generateKeyPairSync('rsa',{modulusLength:2048}).privateKey.export({format:'jwk'});
const provider = new Provider('https://127.0.0.1:'+port,{
 clients, jwks:{keys:[{...jwk,alg:'RS256',use:'sig',kid:'reg1'}]},
 scopes:['openid','alpha','beta'],
 features:{devInteractions:{enabled:false},clientCredentials:{enabled:true},introspection:{enabled:true},revocation:{enabled:true}}
});
https.createServer({key:readFileSync('cert.key'),cert:readFileSync('cert.pem')},provider.callback()).listen(port,'127.0.0.1');
