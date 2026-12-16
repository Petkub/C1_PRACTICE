แบบฝึกหัดภาคปฏิบัติรายเรื่อง สอวน. คอมพิวเตอร์ ค่าย 1 — 12 เรื่อง เรื่องละ 12-25 ข้อ (เรียงจากง่ายไปยาก)
=====================================================================================

เรื่องที่ 1  เงื่อนไขและการคำนวณ      เรื่องที่ 8   simulation และปฏิทิน
เรื่องที่ 2  loop และรูปแบบ          เรื่องที่ 9   set, matrix และตรรกศาสตร์
เรื่องที่ 3  จำนวนเฉพาะและตัวหาร     เรื่องที่ 10  ความสัมพันธ์เวียนเกิดและการนับ
เรื่องที่ 4  เลขโดดและเลขฐาน        เรื่องที่ 11  การเรียงลำดับ
เรื่องที่ 5  array หนึ่งมิติ            เรื่องที่ 12  จัดการข้อมูลด้วย array
เรื่องที่ 6  array สองมิติและตาราง
เรื่องที่ 7  string

โครงสร้างโฟลเดอร์ (ตั้งแต่ v4.0 โจทย์แต่ละข้อมีโฟลเดอร์ของตัวเอง)
  01_Conditions_and_Arithmetic ... 12_Managing_Data_with_Arrays   โฟลเดอร์ของแต่ละเรื่อง
  03_Primes_and_Divisors/                                  ตัวอย่าง: เรื่องที่ 3
      Problems_03_Primes_and_Divisors.pdf   โจทย์ทั้งเรื่อง (หน้าปก + 22 ข้อ)
      Makefile, judge.bat                   ตรวจทั้งเรื่อง หรือทีละข้อ (make 5 / judge 5)
      01/ 02/ ... 22/                       โฟลเดอร์ของแต่ละข้อ
      05/
          03-05.cpp                         ไฟล์คำตอบข้อ 5 (เริ่มต้นเป็นไฟล์ว่าง เขียน code ลงไฟล์นี้ได้เลย)
          05_<ชื่อโจทย์ภาษาอังกฤษ>.pdf          โจทย์ข้อนี้ข้อเดียว
      old/                                  (มีเฉพาะเมื่อโจทย์ถูกเปลี่ยน: ไฟล์ที่คุณเขียนไว้ของโจทย์เดิมเก็บไว้ที่นี่)
  Judge            ตัวตรวจและชุดทดสอบ (ไม่ต้องแก้อะไรในโฟลเดอร์นี้)
  อย่าเปลี่ยนชื่อโฟลเดอร์หรือไฟล์ .cpp (judge ดูว่าเป็นข้อไหนจากชื่อไฟล์ 03-05.cpp หรือจากโฟลเดอร์ 03_.../05)

ถ้าเคยมีชุดเก่า (Topic_1 ... Topic_13): ตอนอัปเดตเป็น v4.0 ไฟล์ N.cpp ที่คุณเขียนไว้จะย้ายไปอยู่ในโฟลเดอร์ของโจทย์ข้อนั้นให้เอง
  (Topic_3/1.cpp -> 03_Primes_and_Divisors/05/03-05.cpp) ไม่มีไฟล์ใดถูกลบหรือเขียนทับ
  v4.1 ปรับโจทย์ให้เหมาะกับค่าย 1: มีโจทย์ง่ายใหม่ต้นเรื่อง ลำดับข้อจึงเปลี่ยน ไฟล์ของคุณย้ายตามโจทย์ให้เอง
  เรื่องที่ 13 รวมเข้ากับเรื่องที่ 12 และโจทย์ที่เอาออกแล้ว ไฟล์ที่คุณเขียนไว้เก็บที่โฟลเดอร์ old/ ของเรื่องนั้น
  โฟลเดอร์ Topic_K เดิมที่ไม่เหลืออะไรของคุณจะถูกเอาออก ถ้ายังมีไฟล์อื่นของคุณอยู่จะคงไว้พร้อมไฟล์ README_MOVED.txt

วิธีตรวจ (ต้องมี Python 3.7+ และ g++) — เลือกวิธีที่สะดวก
  ก) VS Code (ง่ายที่สุด): File > Open Folder... เลือกโฟลเดอร์ C1_Practice (ไม่ใช่โฟลเดอร์ของเรื่อง)
     ต้องเป็นโฟลเดอร์ที่มี Judge อยู่ข้างในทันที (ถ้ามี C1_Practice ซ้อนอยู่ใน C1_Practice ให้เลือกอันข้างใน)
     ถ้ากด Ctrl+Shift+B แล้วขึ้นรายการ g++ / gcc ให้เลือกแทนการตรวจ แปลว่าเปิดผิดโฟลเดอร์
     เปิดไฟล์ที่ทำ เช่น 03_Primes_and_Divisors/05/03-05.cpp แล้วกด Ctrl+Shift+B (Mac: Cmd+Shift+B) = ตรวจข้อนั้น
     ตรวจทั้งเรื่อง: Terminal > Run Task... > Judge whole topic
  ข) terminal ในโฟลเดอร์เรื่องที่ทำ (เช่น cd 03_Primes_and_Divisors)
       Linux / macOS     make          (ทั้งเรื่อง)   make 5          (เฉพาะข้อ 5)
       Windows           judge         (ทั้งเรื่อง)   judge 5         (PowerShell: .\judge 5)
     หรือดับเบิลคลิก judge.bat ในโฟลเดอร์เรื่องนั้น (Windows) เพื่อตรวจทั้งเรื่อง
     (ถ้าไม่มีคำสั่ง make: Linux ใช้ sudo apt install make · macOS มากับ xcode-select --install)
  ค) เรียก judge ตรง ๆ (ทุกระบบ):  ในโฟลเดอร์เรื่อง  python3 ../Judge/judge.py 5
                                  ในโฟลเดอร์ของข้อ  python3 ../../Judge/judge.py
     Windows ใช้ python แทน python3

macOS (ทำครั้งเดียว)
  - ติดตั้ง compiler + Python:  xcode-select --install
  - g++ บน Mac คือ clang ซึ่งไม่มี <bits/stdc++.h>  judge จัดการให้เองแล้ว (ใช้ Judge/include)
    แต่ถ้าจะ compile เองด้วย g++ หรือใน VS Code ให้ติดตั้ง header นี้ครั้งเดียว (ในโฟลเดอร์ C1_Practice):
      sudo mkdir -p /usr/local/include/bits
      sudo cp Judge/include/bits/stdc++.h /usr/local/include/bits/

ตัวเลือกเพิ่มเติม: --tl 2 (เวลาต่อชุดทดสอบ) --ml 128 (หน่วยความจำ MB, ปกติ 64) --stop (หยุดที่ชุดแรกที่ผิด) --ascii --no-color
ดูรายชื่อโจทย์ทั้งหมด: python3 ../Judge/judge.py --list
ถ้าคัดลอกไฟล์ไปที่อื่น ให้คงชื่อ 03-05.cpp ไว้ (judge ดูว่าเป็นข้อไหนจากชื่อไฟล์) หรือระบุเอง: python3 <path>/Judge/judge.py x.cpp 3-5

คะแนน: ข้อละ 100 คิดตามสัดส่วนชุดทดสอบที่ผ่าน · ชุดทดสอบ 5–6 ชุดแรกของแต่ละข้อคือตัวอย่างในโจทย์

ความคืบหน้า: ทุกครั้งที่ตรวจ judge บันทึกคะแนนดีที่สุดของแต่ละข้อไว้ใน Judge/progress.json (ได้ 100 ครั้งแรกจะขึ้นว่า First 100 on this problem!)

Reports to your teacher (Discord) and code copies
  The first time you judge on a computer, the judge asks for the student code your teacher gave you
  (<name>-XXXX; press Enter to skip if you have none yet). In VS Code, click into the terminal panel before typing.
  Then it asks two separate questions:
    1) Send your scores to your teacher? (answer y to get messages in your own Discord channel)
    2) Keep a copy of your code with your teacher? (to move to another computer; n is fine, scores are still sent)
  One login per computer, for every package (C1_Practice, C1_Mock, C2_Practice, C2_Mock; file ~/.config/stupidgrader/student.json,
  Windows: %APPDATA%\stupidgrader\student.json).
  What is sent: your student code, the problem, the score, the result of each test (e.g. AAAW), the run number,
  the time, a checksum of your file, and the code of that problem only when code copies are on (64 KB at most).
  Nothing else from your computer.
  It is sent after you see your result (3 seconds at most). Without internet the judge works as usual and sends
  later ("... waiting to be sent to your teacher"). With both turned off, judging works exactly the same.
  Commands (in a topic folder; on Windows type python instead of python3)
    python3 ../Judge/judge.py --report status        who you are logged in as, login file, last send, results waiting
    python3 ../Judge/judge.py --report off           stop sending scores (--report on starts again)
    python3 ../Judge/judge.py --sync off             stop keeping code copies (--sync on starts again)
    python3 ../Judge/judge.py --login <name>-XXXX    log in or change account; --logout logs out (your files stay)
  Moving to a new computer
    a) Online (code copies must have been on): install the package on the new computer, judge any problem and
       enter the same code; the judge offers to copy your code there. Later: python3 ../Judge/judge.py --pull
    b) Offline: on the old computer run python3 ../Judge/judge.py --backup (it makes
       <package>_backup_<date-time>.zip next to the Judge folder), copy the zip to the new computer and run
       python3 ../Judge/judge.py --restore <zip file>
    Neither one overwrites a file that already has code: an empty file gets its code back; if there is other code
    in it, the copy goes to <topic folder>/old/<problem>_cloud_<date>.cpp (from a zip: _backup_), so you can compare
    and choose.
  Shared computer: put your own code on one line in Judge/.student; this package then uses that file instead.

การอัปเดต: เมื่อต่ออินเทอร์เน็ต judge จะอัปเดตตัวเองจาก GitHub อัตโนมัติ (ตรวจสอบไม่เกินทุก 10 นาที ไฟล์ .cpp ของคุณ
จะไม่ถูกแก้) บังคับตรวจสอบทันที: make update หรือ judge update (Windows) หรือแบบยาว python3 ../Judge/judge.py --update  (เลขเวอร์ชันแสดงในกรอบหัวเรื่อง)
ถ้าอัปเดตไม่สำเร็จ judge จะบอกสาเหตุสั้น ๆ หนึ่งบรรทัด แล้วตรวจโค้ดด้วยเวอร์ชันเดิมตามปกติ ลองใหม่ภายหลังด้วย make update
(เช่น เมื่อเน็ตเร็วขึ้น หรือหลังปิดไฟล์ PDF ที่เปิดค้างไว้) ไฟล์ที่ดาวน์โหลดเสร็จแล้วจะไม่ต้องโหลดซ้ำ
ถ้าสงสัยว่าไฟล์ของ judge เสีย: python3 ../Judge/judge.py --repair  (ตรวจทุกไฟล์ จึงช้ากว่า --update)
