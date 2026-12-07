# Авария 22.11.2026: Kali загрузилась с корнем только для чтения, GUI не поднялся

## Симптом, который видел пользователь

Окно VM просило логин/пароль в текстовом режиме, графический интерфейс не открывался. Плюс жалобы в логах: AdGuard VPN — `Read-only file system`, `gnome-keyring-daemon` то же.

## Цепочка причин (каждая проверена командой, не предположена)

1. `findmnt /` → `ro,relatime`; `/proc/cmdline` → `... ro quiet splash`.
2. `tune2fs -l /dev/sda1` → `Filesystem state: clean`; ошибок EXT4 в `dmesg` нет; `/sys/block/sda/ro` = `0` → **диск и виртуализация ни при чём**.
3. `systemctl status plymouth-read-write` → `active (exited), status=0/SUCCESS`, но внутри:
   `ExecStart=-/usr/bin/plymouth update-root-fs --read-write`
   Минус перед путём = код возврата игнорируется. Plymouth на этой VM сломан (в `dmesg`: `vmwgfx … unsupported hypervisor`, `plymouth-quit.service` failed), поэтому шаг «сделать корень rw» формально прошёл успешно, ничего не сделав.
4. `systemd-remount-fs.service` — `RequiredBy=` пуст, службы нет ни в одном `.wants` каталоге → она вообще не запускалась.
5. Следствие: X-сервер не смог переименовать `/var/log/Xorg.0.log` → fatal → `lightdm` умер 5 раз подряд → `start-limit-hit` → GUI нет.

Итог: **четыре «независимых» сбоя оказались одним** — незавершённым переходом корня в `rw`.

## Что сделано

```bash
# работоспособность сразу
sudo mount -o remount,rw /
systemctl reset-failed lightdm.service && systemctl start lightdm.service   # → active, GUI вернулся

# чтобы следующая загрузка не зависела от Plymouth
sudo ln -s /usr/lib/systemd/system/systemd-remount-fs.service \
     /etc/systemd/system/sysinit.target.wants/systemd-remount-fs.service
sudo systemctl daemon-reload
systemctl start systemd-remount-fs.service    # → active (exited), корень rw
```

VPN поднят заново: `Successfully Connected to FRANKFURT`, выход `173.44.227.13`.

## Не проверено до конца

Штатная загрузка **после** фикса ещё не выполнялась: связь «`systemd-remount-fs` в `sysinit.target.wants`» работает в текущем сеансе, но что она сработает при следующем старте — надо подтвердить реальной перезагрузкой. Если после неё снова увидим `ro`, следующий шаг — убрать `splash` из `GRUB_CMDLINE_LINUX_DEFAULT` (перестать зависеть от Plymouth целиком).

## Правила на будущее

1. `lightdm failed` и «просит логин в консоли» — сначала проверять `findmnt /`, а не пароль и не конфигурацию входа.
2. `ExecStart=-` в юните означает, что «успех» службы ничего не гарантирует: смотреть не `status=0/SUCCESS`, а фактическое состояние.
3. Статические службы без секции `[Install]` нельзя «включить» — их надо связывать через `.wants` symlink, и именно отсутствие связи видно по пустому `RequiredBy=`.
