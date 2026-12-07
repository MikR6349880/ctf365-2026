# Тренировочный стенд: цели и доступ (22.11.2026)

## Метасеть

| Хост | Адрес | MAC | Роль |
|---|---|---|---|
| ROUTER-MODEL | LAN-GW-IP | MAC-GW | роутер, **не трогать** |
| HOSTNAME-HOST | LAN-HOST-IP | MAC-HOST | Windows-хост |
| kali | LAN-KALI-IP | MAC-KALI | атакующая VM, `ssh kali` |
| **Metasploitable-2** | **LAN-TARGET-IP** | MAC-TARGET | **разрешённая цель тренировки** |
| DEVICE-OTHER | LAN-OTHER-IP | MAC-OTHER | чужое устройство, не трогать |

Точные адреса и MAC — в `notes/lab-targets.local.md` (лежит в рабочей копии, но вне git за счёт маски `*.local.md`): они нужны для бронирования DHCP и опознания VM по `VBoxManage`, а не для отчёта.

Идентификация Metasploitable подтверждена двумя независимыми признаками: MAC совпал с `VBoxManage showvminfo "Metasploitable-2"` и по открытым портам — канонический профиль образа.

## Metasploitable-2 (адрес — в `notes/lab-targets.local.md`)

VM запущена, Bridged на кабельный адаптер (тот же, что у Kali). Открытые TCP-порты (полный скан 1–65535, 22.11.2026):

```
21 ftp        22 ssh        23 telnet     25 smtp       53 dns
80 http       111 rpcbind  139 netbios   445 smb       512 exec
513 login     514 shell    1099 rmiregistry           1524 ingreslock
2049 nfs      2121 ftp (ProFTPD 1.3.1)                3306 mysql
3632 distccd 5432 postgres 5900 vnc      6000 X11      6667 irc
6697 ircs     8009 ajp13    8180 tomcat   8787 java ws
34368 40345 41132 56712 (rpc-порты)
```

Проверено сканом версий: `21/tcp = vsftpd 2.3.4` (та самая версия с бэкдором), `2121/tcp = ProFTPD 1.3.1`, `6200/tcp` закрыт — бэкдор vsftpd ещё не активирован (он поднимает слушателя на 6200 только после логина с маркером `:)`).

Классические векторы образа (для тренировки, не для платформы чемпионата): бэкдор vsftpd 2.3.4 (21), `distccd` RCE (3632), Samba `usermap_script` (139/445), UnrealIRCd opMe backdoor (6667), MySQL root без пароля (3306), Tomcat manager со слабым паролем (8180/8009), VNC без пароля (5900), r-services (512–514), PostgreSQL, ProFTPD (2121), SSH-ключи образа.

## Правила работы с этой целью

- Цель локальная, учебная, принадлежит нам — ограничения платформы CTF365 (≤5 запросов/сек, «только системы из задания») к ней не применяются, но здравый смысл обязателен: без фуда, `nmap -T4` и единичные эксплойты.
- Соседей по сети (роутер, телефон, хост) не сканировать и не атаковать.
- **У Metasploitable-2 нет ни одного снапшота** (проверено `VBoxManage snapshot "Metasploitable-2" list`). Перед экспериментами, способными испортить образ, снапшот нужно создать — иначе восстановление означает повторную распаковку образа.

## Доступ

```bash
ssh kali                          # адрес VM и MAC — в notes/lab-targets.local.md, ключ ~/.ssh/kali_ctf
ssh -o BatchMode=yes kali "nmap -sV -p 21,22,23,80,139,445,3306,5900,8180 LAN-TARGET-IP"
```

Учётки образа Metasploitable-2 по умолчанию: `msfadmin`/`msfadmin` (и `user`/`user`, `postgres`/`postgres`, `root`/`root`).
