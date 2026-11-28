// edge-verifier.c — mbedTLS 3.6 PSA-direct Ed25519 replay (ESP32/ESP-IDF stack)
// Usage: gcc -I<mb>/include edge-verifier.c -L<mb>/library -lmbedcrypto -o edge-verifier && ./edge-verifier
// Vector file /tmp/vectors_flat.txt: MSG=<hex> then order|cls|pub_hex|sig_hex per line
#include <psa/crypto.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* 2026-11-28 fix (Brennan Zambo review of v0.2): 0x4101 is not the Twisted
 * Edwards public key type. The correct raw encoding is
 * PSA_KEY_TYPE_ECC_PUBLIC_KEY(PSA_ECC_FAMILY_TWISTED_EDWARDS) = 0x4142.
 * mbedTLS 3.6.2 defines no PSA_KEY_TYPE_ED25519_PUBLIC_KEY macro, so the
 * fallback literal is the one that compiles; both values fail identically on
 * a factory-default build (zero Ed25519 symbols), so the measured verdict is
 * unchanged - this is a reference-implementation precision fix. */
#ifndef PSA_KEY_TYPE_ED25519_PUBLIC_KEY
#define PSA_KEY_TYPE_ED25519_PUBLIC_KEY ((psa_key_type_t)0x4142)
#endif
#ifndef PSA_ALG_PURE_EDDSA
#define PSA_ALG_PURE_EDDSA ((psa_algorithm_t)0x06000D00)
#endif
static int unhex(const char*h,unsigned char*o){int n=strlen(h)/2;for(int i=0;i<n;i++){unsigned v;sscanf(h+2*i,"%2x",&v);o[i]=v;}return n;}
int main(){
    if(psa_crypto_init()!=PSA_SUCCESS){printf("PSA INIT FAIL\n");return 1;}
    FILE*f=fopen("/tmp/vectors_flat.txt","r");
    char line[4096]; unsigned char msg[256],sig[128],pub[64];
    char msgline[600]; fgets(msgline,600,f);
    int mlen=unhex(msgline+4,msg);
    int idx=0,acc=0,rej=0;
    while(fgets(line,4096,f)){
        char*order=strtok(line,"|"); char*cls=strtok(NULL,"|");
        char*pubh=strtok(NULL,"|"); char*sigh=strtok(NULL,"|");
        if(!pubh||!sigh)break;
        int plen=unhex(pubh,pub); int slen=unhex(sigh,sig);
        mbedtls_svc_key_id_t key;
        psa_key_attributes_t attr=psa_key_attributes_init();
        psa_set_key_type(&attr,PSA_KEY_TYPE_ED25519_PUBLIC_KEY);
        psa_set_key_usage_flags(&attr,PSA_KEY_USAGE_VERIFY_MESSAGE);
        psa_status_t ip=psa_import_key(&attr,pub,plen,&key);
        psa_status_t vr=(ip==PSA_SUCCESS)?psa_verify_message(key,PSA_ALG_PURE_EDDSA,msg,mlen,sig,slen):(psa_status_t)-2;
        printf("V order=%s cls=%-16s import=%ld verify=%ld -> %s\n",order,cls,(long)ip,(long)vr,(vr==0)?"ACCEPT(forgery!)":"reject");
        if(vr==0)acc++;else rej++;
        idx++;
    }
    printf("SUMMARY: %d vectors, %d ACCEPTED-forgeries, %d rejected\n",idx,acc,rej);
    fclose(f); return 0;
}
