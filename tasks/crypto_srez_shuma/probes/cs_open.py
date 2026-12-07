import sys, json, re
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import HKDF
from Crypto.Hash import SHA256
base = '/home/kali/cases/crypto_srez_shuma/extract/assets/packets/'
INFO = b'CTF365/LastClearing/oscilloscope/archive-v4'
keys = [bytes.fromhex(h) for h in sys.argv[1:]]
for name in ('R7-A071.json', 'R7-B071.json'):
    pk = json.load(open(base + name))
    salt = bytes.fromhex(pk['salt'])
    nonce = bytes.fromhex(pk['nonce'])
    aad = bytes.fromhex(pk['aad'])
    ct = bytes.fromhex(pk['ciphertext_and_tag'])
    for ki, K in enumerate(keys):
        okm = HKDF(master=K, key_len=32, salt=salt, hashmod=SHA256, num_keys=1, context=INFO)
        c = AES.new(okm, AES.MODE_GCM, nonce=nonce)
        c.update(aad)
        try:
            pt = c.decrypt_and_verify(ct[:-16], ct[-16:])
        except ValueError:
            print(f'{name} key#{ki}: tag FAIL')
            continue
        print(f'{name} key#{ki}: OPEN')
        print(pt.decode('utf-8', 'replace'))
        for m in re.findall(rb'CTF365\{[^}]{1,200}\}', pt):
            print('FLAG:', m.decode())
print('DONE')
