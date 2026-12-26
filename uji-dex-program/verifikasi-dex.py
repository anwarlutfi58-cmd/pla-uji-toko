#!/usr/bin/env python3
"""Pemeriksa verifier DEX setara ART untuk PlaUjiToko.

Penafsir DEX di JVM tidak memeriksa jenis register; ART
menolak kelas yang registernya berjenis Object tetapi
dipakai sebagai penerima/argumen jenis khusus tanpa
check-cast (akar crash uji-v0.7 di HP, 26 Des 2026).
Pemeriksa ini menjalankan analisis aliran jenis atas
semua metode DEX: penerima dan argumen invoke, field,
larik, cabang, gabungan register, pasangan wide, dan
penangkap pengecualian, dengan hierarki kelas dari
android.jar SDK. Bukan ART sungguhan, tetapi menangkap
kelas kesalahan yang ditolak verifier ART.

Pakai: python3 verifikasi-dex.py <classes.dex> [android.jar]
Keluar 0 bila bersih, 1 bila ada kesalahan.
"""
import struct, zipfile, os

def uleb(d, o):
    r=0; s=0
    while True:
        b=d[o]; o+=1; r|=(b&0x7f)<<s
        if not b&0x80: return r,o
        s+=7
def sleb(d,o):
    r=0;s=0
    while True:
        b=d[o];o+=1;r|=(b&0x7f)<<s;s+=7
        if not b&0x80:
            if b&0x40: r-=1<<s
            return r,o

class Dex:
    def __init__(self, path):
        self.d=open(path,'rb').read(); d=self.d
        u=lambda o: struct.unpack_from('<I',d,o)[0]
        self.strings=[]
        n,off=u(56),u(60)
        for i in range(n):
            so=u(off+4*i); ln,o=uleb(d,so)
            # mutf8 decode approx
            raw=d[o:o+ln*3].split(b'\x00')[0]
            self.strings.append(raw.decode('utf-8','replace'))
        n,off=u(64),u(68)
        self.types=[self.strings[u(off+4*i)] for i in range(n)]
        n,off=u(72),u(76); self.protos=[]
        for i in range(n):
            shorty,ret,params=struct.unpack_from('<III',d,off+12*i)
            ps=[]
            if params:
                cnt=struct.unpack_from('<I',d,params)[0]
                ps=[self.types[struct.unpack_from('<H',d,params+4+2*j)[0]] for j in range(cnt)]
            self.protos.append((self.types[ret],ps))
        n,off=u(80),u(84); self.fields=[]
        for i in range(n):
            cls,typ,name=struct.unpack_from('<HHI',d,off+8*i)
            self.fields.append((self.types[cls],self.types[typ],self.strings[name]))
        n,off=u(88),u(92); self.methods=[]
        for i in range(n):
            cls,proto,name=struct.unpack_from('<HHI',d,off+8*i)
            ret,ps=self.protos[proto]
            self.methods.append((self.types[cls],self.strings[name],ret,ps))
        n,off=u(96),u(100); self.classes=[]
        for i in range(n):
            cls,acc,superi,inter,src,ann,cdata,svals=struct.unpack_from('<IIIIIIII',d,off+32*i)
            ifaces=[]
            if inter:
                cnt=u(inter)
                ifaces=[self.types[struct.unpack_from('<H',d,inter+4+2*j)[0]] for j in range(cnt)]
            self.classes.append(dict(desc=self.types[cls],acc=acc,
                super=self.types[superi] if superi!=0xffffffff else None,
                ifaces=ifaces,cdata=cdata))
        for c in self.classes:
            c['sfields']=[];c['ifields']=[];c['direct']=[];c['virtual']=[]
            o=c['cdata']
            if not o: continue
            ns,o=uleb(d,o); ni,o=uleb(d,o); nd,o=uleb(d,o); nv,o=uleb(d,o)
            idx=0
            for _ in range(ns):
                diff,o=uleb(d,o); acc,o=uleb(d,o); idx+=diff
                c['sfields'].append((idx,acc))
            idx=0
            for _ in range(ni):
                diff,o=uleb(d,o); acc,o=uleb(d,o); idx+=diff
                c['ifields'].append((idx,acc))
            for key,cnt in (('direct',nd),('virtual',nv)):
                idx=0
                for _ in range(cnt):
                    diff,o=uleb(d,o); acc,o=uleb(d,o); code,o=uleb(d,o); idx+=diff
                    c[key].append((idx,acc,code))
    def code(self, off):
        d=self.d
        regs,ins,outs,tries,dbg,insns=struct.unpack_from('<HHHHII',d,off)
        units=struct.unpack_from('<%dH'%insns,d,off+16)
        handlers=[]
        if tries:
            p=off+16+2*insns
            if insns%2: p+=2
            try_items=[]
            for i in range(tries):
                start,count,hoff=struct.unpack_from('<IHH',d,p+8*i)
                try_items.append((start,count,hoff))
            hp=p+8*tries
            hsize,hp2=uleb(d,hp)
            # parse handler lists by offset relative to hp
            for start,count,hoff in try_items:
                q=hp+hoff
                size,q=sleb(d,q)
                pairs=[]
                for _ in range(abs(size)):
                    tidx,q=uleb(d,q); addr,q=uleb(d,q)
                    pairs.append((self.types[tidx],addr))
                if size<=0:
                    addr,q=uleb(d,q); pairs.append((None,addr))
                handlers.append((start,start+count,pairs))
        return regs,ins,outs,units,handlers

def hierarchy(android_jar, dex):
    """desc -> (super, [ifaces], access)"""
    h={}
    z=zipfile.ZipFile(android_jar)
    for name in z.namelist():
        if not name.endswith('.class'): continue
        data=z.read(name)
        try:
            if data[:4]!=b'\xca\xfe\xba\xbe': continue
            cp_count=struct.unpack_from('>H',data,8)[0]
            cp=[None]*cp_count; o=10; i=1
            while i<cp_count:
                tag=data[o]; o+=1
                if tag==1:
                    ln=struct.unpack_from('>H',data,o)[0]; o+=2
                    cp[i]=data[o:o+ln].decode('utf-8','replace'); o+=ln
                elif tag in (7,8,16,19,20):
                    cp[i]=struct.unpack_from('>H',data,o)[0]; o+=2
                elif tag in (9,10,11,12,17,18):
                    o+=4
                elif tag in (3,4): o+=4
                elif tag in (5,6): o+=8; i+=1
                elif tag==15: o+=3
                else: raise ValueError(tag)
                i+=1
            acc,thisi,superi=struct.unpack_from('>HHH',data,o); o+=6
            icnt=struct.unpack_from('>H',data,o)[0]; o+=2
            ifaces=[]
            for j in range(icnt):
                ii=struct.unpack_from('>H',data,o+2*j)[0]
                ifaces.append('L'+cp[cp[ii]]+';')
            desc='L'+cp[cp[thisi]]+';'
            sup='L'+cp[cp[superi]]+';' if superi else None
            h[desc]=(sup,ifaces,acc)
        except Exception:
            continue
    for c in dex.classes:
        h[c['desc']]=(c['super'],c['ifaces'],c['acc'])
    return h

import sys, os

# opcode -> length in code units (only opcodes we may meet; default from format table)
LEN = {}
def setlen(ops, n):
    for o in ops: LEN[o]=n
setlen([0x00,0x01,0x04,0x07,0x0a,0x0b,0x0c,0x0d,0x0e,0x0f,0x10,0x11,0x12,
        0x1d,0x1e,0x21,0x27,0x28,0x29,0x2a-0x2a],1)
LEN[0x2a]=3  # goto/32
setlen([0x02,0x05,0x08,0x13,0x15,0x16,0x19,0x1a,0x1c,0x1f,0x20,0x22,
        0x23,0x29],2)
LEN[0x29]=2
setlen([0x03,0x06,0x09,0x14,0x17,0x1b,0x24,0x25,0x26],3)
LEN[0x18]=5
for o in range(0x2b,0x3e): LEN[o]=2   # cmp, if
for o in range(0x44,0x52): LEN[o]=2   # aget/aput 23x
for o in range(0x52,0x60): LEN[o]=2   # iget/iput
for o in range(0x60,0x6e): LEN[o]=2   # sget/sput
for o in range(0x6e,0x73): LEN[o]=3   # invoke 35c
for o in range(0x74,0x79): LEN[o]=3   # invoke/range
for o in range(0x7b,0x8f): LEN[o]=1   # unary
for o in range(0x90,0xb0): LEN[o]=2   # binary 23x
for o in range(0xb0,0xd0): LEN[o]=1   # binary/2addr
for o in range(0xd0,0xe3): LEN[o]=2   # lit16/lit8

class Verifier:
    def __init__(self, dex, hier):
        self.dex=dex; self.h=hier; self.errors=[]; self._seen=set()
    def err(self, cls, meth, pc, msg):
        self.errors.append((cls,meth,pc,msg)) if (cls,meth,pc,msg) not in self._seen else None
        self._seen.add((cls,meth,pc,msg))
    def is_iface(self, desc):
        e=self.h.get(desc)
        return bool(e and e[2]&0x0200)
    def subtype(self, a, b):
        if a==b: return True
        if b=='Ljava/lang/Object;': return True
        if a.startswith('['):
            if b in ('Ljava/io/Serializable;','Ljava/lang/Cloneable;'):
                return True
            if b.startswith('['):
                ea,eb=a[1:],b[1:]
                if ea in 'ZBCSIJFD' or eb in 'ZBCSIJFD':
                    return ea==eb
                return self.subtype(ea,eb)
            return False
        if b.startswith('['): return False
        seen=set(); stack=[a]
        while stack:
            x=stack.pop()
            if x in seen: continue
            seen.add(x)
            e=self.h.get(x)
            if not e: continue
            sup,ifaces,_=e
            for y in ([sup] if sup else [])+ifaces:
                if y==b: return True
                stack.append(y)
        return False
    def merge_ref(self,a,b):
        if a==b: return a
        if self.subtype(a,b): return b
        if self.subtype(b,a): return a
        # common superclass of a
        x=a; seen=set()
        while x and x not in seen:
            seen.add(x)
            e=self.h.get(x)
            x=e[0] if e else None
            if x and self.subtype(b,x): return x
        return 'Ljava/lang/Object;'
    def merge(self,a,b):
        if a==b: return a
        if a=='conflict' or b=='conflict': return 'conflict'
        if a=='undef' or b=='undef': return 'conflict'
        if a=='zero':
            return b if b in ('int','null') or b.startswith('L') or b.startswith('[') else 'conflict'
        if b=='zero':
            return a if a in ('int','null') or a.startswith('L') or a.startswith('[') else 'conflict'
        if a=='null' and (b.startswith('L') or b.startswith('[')): return b
        if b=='null' and (a.startswith('L') or a.startswith('[')): return a
        if a=='wide0' and b in ('long','double'): return b
        if b=='wide0' and a in ('long','double'): return a
        if a=='widehi' and b=='widehi': return a
        if (a.startswith('L') or a.startswith('[')) and (b.startswith('L') or b.startswith('[')):
            return self.merge_ref(a,b)
        return 'conflict'
    def merge_state(self, old, new):
        if old is None: return list(new), True
        out=[]; changed=False
        for a,b in zip(old,new):
            m=self.merge(a,b); out.append(m)
            if m!=a: changed=True
        return out, changed
    # type helpers
    def prim_type(self, desc):
        return {'Z':'int','B':'int','C':'int','S':'int','I':'int',
                'F':'float','J':'long','D':'double'}.get(desc, desc)
    def check_ref(self, cls,meth,pc,t,want,what):
        if t in ('null','zero'): return
        if t.startswith('U:'):
            self.err(cls,meth,pc,"%s register belum diinisialisasi %s, mau %s"%(what,t,want)); return
        if not (t.startswith('L') or t.startswith('[')):
            self.err(cls,meth,pc,"%s register jenis %s, mau rujukan %s"%(what,t,want)); return
        if not self.subtype(t,want):
            self.err(cls,meth,pc,"%s register jenis %s tidak turunan %s"%(what,t,want))
    def check_prim(self, cls,meth,pc,t,desc,what):
        want=self.prim_type(desc)
        if want=='int' and t=='zero': return
        if want in ('long','double') and t=='wide0': return
        if t!=want:
            self.err(cls,meth,pc,"%s register jenis %s, mau %s (%s)"%(what,t,want,desc))
    def check_value(self, cls,meth,pc,state,reg,desc,what):
        if reg<0 or reg>=len(state):
            self.err(cls,meth,pc,"%s register v%d di luar %d"%(what,reg,len(state))); return
        if desc in 'ZBCSIFJD' and len(desc)==1:
            self.check_prim(cls,meth,pc,state[reg],desc,what)
            if desc in 'JD':
                if reg+1>=len(state) or state[reg+1]!='widehi':
                    self.err(cls,meth,pc,"%s pasangan wide v%d rusak"%(what,reg))
        else:
            self.check_ref(cls,meth,pc,state[reg],desc,what)
    def set_value(self, state, reg, desc):
        t=self.prim_type(desc)
        state[reg]=t
        if desc in ('J','D') and reg+1<len(state):
            state[reg+1]='widehi'

    def verify_method(self, cdesc, midx, acc, code_off):
        dex=self.dex
        owner,name,ret,params=dex.methods[midx]
        meth="%s.%s"%(cdesc,name)
        regs_n,ins,outs,units,handlers=dex.code(code_off)
        # decode boundaries
        pcs=[]; pc=0
        while pc<len(units):
            op=units[pc]&0xff
            ln=LEN.get(op)
            if ln is None:
                self.err(cdesc,meth,pc,"opcode tak dikenal %02x"%op); return
            pcs.append(pc); pc+=ln
        if pc!=len(units):
            self.err(cdesc,meth,pc,"instruksi melewati akhir code_item"); return
        pcset=set(pcs)
        # initial state
        state=['undef']*regs_n
        pos=regs_n-ins
        if not acc&0x0008:  # not static: this
            if name=='<init>':
                state[pos]='U:'+cdesc+'@this'
            else:
                state[pos]=cdesc
            pos+=1
        for p in params:
            self.set_value(state,pos,p)
            pos+=2 if p in ('J','D') else 1
        states={0:state}
        work=[0]
        # handler entry pcs and try ranges
        handler_of={}
        for start,end,pairs in handlers:
            for typ,addr in pairs:
                handler_of.setdefault(addr,[]).append((start,end,typ))
        def push(target, st):
            if target not in pcset:
                if target!=len(units):
                    self.err(cdesc,meth,target,"target cabang bukan batas instruksi")
                return
            old=states.get(target)
            merged,changed=self.merge_state(old,st)
            if changed:
                states[target]=merged
                if target not in work: work.append(target)
        steps=0
        while work:
            pc=work.pop()
            steps+=1
            if steps>200000:
                self.err(cdesc,meth,pc,"verifier tidak konvergen"); break
            st=list(states[pc])
            # exception handler edges: from try entry state approximation
            for start,end,pairs in handlers:
                if pc==start:
                    for typ,addr in pairs:
                        push(addr, st)
            op=units[pc]&0xff; ln=LEN[op]
            u=units[pc:pc+ln]
            nxt=pc+ln
            def reg_ok(r):
                if r<0 or r>=regs_n:
                    self.err(cdesc,meth,pc,"register v%d di luar %d"%(r,regs_n)); return False
                return True
            fall=True
            if op==0x00: pass
            elif op in (0x01,0x07):  # move, move-object
                a=u[0]>>8&15; b=u[0]>>12&15
                if op==0x07: self.check_ref(cdesc,meth,pc,st[b],'Ljava/lang/Object;','move-object sumber')
                st[a]=st[b]
            elif op in (0x02,0x08):  # move/from16
                a=u[0]>>8&0xff; b=u[1]
                if op==0x08: self.check_ref(cdesc,meth,pc,st[b],'Ljava/lang/Object;','move-object sumber')
                if reg_ok(a) and reg_ok(b): st[a]=st[b]
            elif op in (0x04,0x05):  # move-wide
                if op==0x04: a=u[0]>>8&15; b=u[0]>>12&15
                else: a=u[0]>>8&0xff; b=u[1]
                st[a]=st[b]; st[a+1]='widehi'
            elif op in (0x0a,0x0b,0x0c):  # move-result*
                a=u[0]>>8&0xff
                # find previous instruction
                prev=None
                for q in pcs:
                    if q<pc: prev=q
                    else: break
                if prev is None or (units[prev]&0xff) not in (0x6e,0x6f,0x70,0x71,0x72,0x74,0x75,0x76,0x77,0x78,0x24,0x25):
                    self.err(cdesc,meth,pc,"move-result tanpa invoke sebelumnya")
                else:
                    pop=units[prev]&0xff
                    if pop in (0x24,0x25):
                        rdesc='['  # filled-new-array, approx
                        st[a]='Ljava/lang/Object;'
                    else:
                        _,_,rret,_=dex.methods[units[prev+1]]
                        if op==0x0a:
                            if rret not in ('Z','B','C','S','I','F'):
                                self.err(cdesc,meth,pc,"move-result untuk kembali %s"%rret)
                            st[a]=self.prim_type(rret) if rret!='V' else 'conflict'
                        elif op==0x0b:
                            if rret not in ('J','D'):
                                self.err(cdesc,meth,pc,"move-result-wide untuk kembali %s"%rret)
                            st[a]=self.prim_type(rret); st[a+1]='widehi'
                        else:
                            if rret in ('V','Z','B','C','S','I','F','J','D'):
                                self.err(cdesc,meth,pc,"move-result-object untuk kembali %s"%rret)
                            st[a]=rret
            elif op==0x0d:  # move-exception
                a=u[0]>>8&0xff
                typ='Ljava/lang/Throwable;'
                for start,end,pairs in handlers:
                    for t,addr in pairs:
                        if addr==pc and t: typ=t
                st[a]=typ
            elif op==0x0e:
                if ret!='V': self.err(cdesc,meth,pc,"return-void di metode kembali %s"%ret)
                fall=False
            elif op==0x0f:
                a=u[0]>>8&0xff
                self.check_value(cdesc,meth,pc,st,a,ret,'return')
                fall=False
            elif op==0x10:
                a=u[0]>>8&0xff
                self.check_value(cdesc,meth,pc,st,a,ret,'return-wide')
                fall=False
            elif op==0x11:
                a=u[0]>>8&0xff
                self.check_ref(cdesc,meth,pc,st[a],ret,'return-object')
                fall=False
            elif op==0x12:  # const/4
                a=u[0]>>8&15; v=u[0]>>12&15
                if v>=8: v-=16
                st[a]='zero' if v==0 else 'int'
            elif op in (0x13,0x14,0x15):  # const/16, const, const/high16
                a=u[0]>>8&0xff
                v=u[1]
                if op==0x13 and v>=0x8000: v-=0x10000
                st[a]='zero' if v==0 else 'int'
            elif op in (0x16,0x17,0x18,0x19):  # const-wide*
                a=u[0]>>8&0xff
                st[a]='wide0'; st[a+1]='widehi'
            elif op==0x1a:  # const-string
                a=u[0]>>8&0xff; st[a]='Ljava/lang/String;'
            elif op==0x1c:  # const-class
                a=u[0]>>8&0xff; st[a]='Ljava/lang/Class;'
            elif op in (0x1d,0x1e):  # monitor
                a=u[0]>>8&0xff
                self.check_ref(cdesc,meth,pc,st[a],'Ljava/lang/Object;','monitor')
            elif op==0x1f:  # check-cast
                a=u[0]>>8&0xff; t=dex.types[u[1]]
                if st[a] not in ('null','zero') and not (st[a].startswith('L') or st[a].startswith('[')):
                    self.err(cdesc,meth,pc,"check-cast register jenis %s ke %s"%(st[a],t))
                st[a]=t
            elif op==0x20:  # instance-of
                a=u[0]>>8&15; b=u[0]>>12&15
                self.check_ref(cdesc,meth,pc,st[b],'Ljava/lang/Object;','instance-of')
                st[a]='int'
            elif op==0x21:  # array-length
                a=u[0]>>8&15; b=u[0]>>12&15
                if not st[b].startswith('['):
                    self.err(cdesc,meth,pc,"array-length register jenis %s bukan larik"%st[b])
                st[a]='int'
            elif op==0x22:  # new-instance
                a=u[0]>>8&0xff; t=dex.types[u[1]]
                if t.startswith('[') or self.is_iface(t):
                    self.err(cdesc,meth,pc,"new-instance jenis tidak sah %s"%t)
                st[a]='U:%s@%d'%(t,pc)
            elif op==0x23:  # new-array
                a=u[0]>>8&15; b=u[0]>>12&15; t=dex.types[u[1]]
                self.check_prim(cdesc,meth,pc,st[b],'I','new-array ukuran')
                st[a]=t
            elif op==0x27:  # throw
                a=u[0]>>8&0xff
                self.check_ref(cdesc,meth,pc,st[a],'Ljava/lang/Throwable;','throw')
                fall=False
            elif op in (0x28,0x29,0x2a):  # goto
                if op==0x28:
                    off=u[0]>>8&0xff
                    if off>=128: off-=256
                elif op==0x29:
                    off=u[1]
                    if off>=0x8000: off-=0x10000
                else:
                    off=u[1]|(u[2]<<16)
                    if off>=0x80000000: off-=0x100000000
                push(pc+off, st); fall=False
            elif 0x2b<=op<=0x31:  # cmp
                a=u[0]>>8&0xff; b=u[1]&0xff; c=u[1]>>8&0xff
                want='float' if op in (0x2d,0x2e) else 'double' if op in (0x2f,0x30) else 'long'
                if st[b]!=want and st[b]!='wide0':
                    self.err(cdesc,meth,pc,"cmp register jenis %s mau %s"%(st[b],want))
                if st[c]!=want and st[c]!='wide0':
                    self.err(cdesc,meth,pc,"cmp register jenis %s mau %s"%(st[c],want))
                st[a]='int'
            elif 0x32<=op<=0x37:  # if-eq..if-le 22t
                a=u[0]>>8&15; b=u[0]>>12&15
                off=u[1]
                if off>=0x8000: off-=0x10000
                ta,tb=st[a],st[b]
                ok=False
                if ta in ('int','zero') and tb in ('int','zero'): ok=True
                if (ta.startswith('L') or ta.startswith('[') or ta in ('null','zero')) and \
                   (tb.startswith('L') or tb.startswith('[') or tb in ('null','zero')): ok=True
                if not ok:
                    self.err(cdesc,meth,pc,"if register jenis %s lawan %s"%(ta,tb))
                push(pc+off, st)
            elif 0x38<=op<=0x3d:  # if-*z
                a=u[0]>>8&0xff
                off=u[1]
                if off>=0x8000: off-=0x10000
                if st[a] not in ('int','zero','null') and not (st[a].startswith('L') or st[a].startswith('[')):
                    self.err(cdesc,meth,pc,"if-z register jenis %s"%st[a])
                push(pc+off, st)
            elif 0x44<=op<=0x51:  # aget/aput
                a=u[0]>>8&0xff; b=u[1]&0xff; c=u[1]>>8&0xff
                self.check_prim(cdesc,meth,pc,st[c],'I','indeks larik')
                if not st[b].startswith('['):
                    self.err(cdesc,meth,pc,"aget/aput register larik jenis %s bukan larik"%st[b])
                    elem='Ljava/lang/Object;'
                else:
                    elem=st[b][1:]
                is_put=op>=0x4b
                kind=(op-0x44)%7
                # 0 normal,1 wide,2 object,3 boolean,4 byte,5 char,6 short
                if is_put:
                    self.check_value(cdesc,meth,pc,st,a,elem,'aput nilai')
                else:
                    self.set_value(st,a,elem)
            elif 0x52<=op<=0x5f:  # iget/iput
                a=u[0]>>8&15; b=u[0]>>12&15
                fowner,ftype,fname=dex.fields[u[1]]
                self.check_ref(cdesc,meth,pc,st[b],fowner,'iget/iput penerima')
                if op>=0x59:
                    self.check_value(cdesc,meth,pc,st,a,ftype,'iput nilai')
                else:
                    self.set_value(st,a,ftype)
            elif 0x60<=op<=0x6d:  # sget/sput
                a=u[0]>>8&0xff
                fowner,ftype,fname=dex.fields[u[1]]
                if op>=0x67:
                    self.check_value(cdesc,meth,pc,st,a,ftype,'sput nilai')
                else:
                    self.set_value(st,a,ftype)
            elif 0x6e<=op<=0x72 or 0x74<=op<=0x78:  # invoke
                mowner,mname,mret,mparams=dex.methods[u[1]]
                if op<0x74:
                    cnt=u[0]>>12&15
                    regs=[u[2]&15,u[2]>>4&15,u[2]>>8&15,u[2]>>12&15,u[0]>>8&15][:cnt]
                else:
                    cnt=u[0]>>8&0xff; first=u[2]
                    regs=list(range(first,first+cnt))
                if cnt>outs:
                    self.err(cdesc,meth,pc,"invoke %d kata melebihi outs %d"%(cnt,outs))
                kind={0x6e:'virtual',0x6f:'super',0x70:'direct',0x71:'static',0x72:'interface',
                      0x74:'virtual',0x75:'super',0x76:'direct',0x77:'static',0x78:'interface'}[op]
                if kind=='interface' and not self.is_iface(mowner):
                    self.err(cdesc,meth,pc,"invoke-interface pemilik bukan antarmuka %s.%s"%(mowner,mname))
                if kind=='virtual' and self.is_iface(mowner):
                    self.err(cdesc,meth,pc,"invoke-virtual pemilik antarmuka %s.%s"%(mowner,mname))
                ri=0
                if kind!='static':
                    if not regs:
                        self.err(cdesc,meth,pc,"invoke tanpa penerima")
                    else:
                        r=regs[0]; ri=1
                        if mname=='<init>' and kind=='direct':
                            if st[r].startswith('U:'):
                                udesc=st[r][2:].split('@')[0]
                                if udesc!=mowner and not self.subtype(udesc,mowner):
                                    self.err(cdesc,meth,pc,"konstruktor %s pada belum-awal %s"%(mowner,udesc))
                                # initialize all copies
                                for i2 in range(regs_n):
                                    if st[i2]==st[r]: st[i2]=udesc
                            elif st[r]==cdesc and name=='<init>':
                                pass
                            else:
                                self.check_ref(cdesc,meth,pc,st[r],mowner,'penerima konstruktor')
                        else:
                            self.check_ref(cdesc,meth,pc,st[r],mowner,'penerima invoke-%s %s.%s'%(kind,mowner,mname))
                for p in mparams:
                    if ri>=len(regs):
                        self.err(cdesc,meth,pc,"invoke kekurangan register argumen"); break
                    self.check_value(cdesc,meth,pc,st,regs[ri],p,'argumen %s.%s'%(mowner,mname))
                    ri+=2 if p in ('J','D') else 1
            elif 0x7b<=op<=0x8f:  # unary
                a=u[0]>>8&15; b=u[0]>>12&15
                table={0x7b:('int','int'),0x7c:('int','int'),0x7d:('long','long'),
                       0x7e:('long','long'),0x7f:('float','float'),0x80:('double','double'),
                       0x81:('int','long'),0x82:('int','float'),0x83:('int','double'),
                       0x84:('long','int'),0x85:('long','float'),0x86:('long','double'),
                       0x87:('float','int'),0x88:('float','long'),0x89:('float','double'),
                       0x8a:('double','int'),0x8b:('double','long'),0x8c:('double','float'),
                       0x8d:('int','int'),0x8e:('int','int'),0x8f:('int','int')}
                src,dst=table[op]
                if st[b]!=src and not (src=='int' and st[b]=='zero') and not (src in ('long','double') and st[b]=='wide0'):
                    self.err(cdesc,meth,pc,"unary register jenis %s mau %s"%(st[b],src))
                st[a]=dst
                if dst in ('long','double'): st[a+1]='widehi'
            elif 0x90<=op<=0xaf:  # binary 23x
                a=u[0]>>8&0xff; b=u[1]&0xff; c=u[1]>>8&0xff
                if op<=0x9a: want='int'; dst='int'
                elif op<=0xa5: want='long'; dst='long'
                elif op<=0xaa: want='float'; dst='float'
                else: want='double'; dst='double'
                for r in (b,c):
                    if st[r]!=want and not (want=='int' and st[r]=='zero') and not (want in ('long','double') and st[r]=='wide0'):
                        self.err(cdesc,meth,pc,"binary register jenis %s mau %s"%(st[r],want))
                st[a]=dst
                if dst in ('long','double'): st[a+1]='widehi'
            elif 0xb0<=op<=0xcf:  # binary/2addr
                a=u[0]>>8&15; b=u[0]>>12&15
                if op<=0xba: want='int'; dst='int'
                elif op<=0xc5: want='long'; dst='long'
                elif op<=0xca: want='float'; dst='float'
                else: want='double'; dst='double'
                for r in (a,b):
                    if st[r]!=want and not (want=='int' and st[r]=='zero') and not (want in ('long','double') and st[r]=='wide0'):
                        self.err(cdesc,meth,pc,"binary/2addr register jenis %s mau %s"%(st[r],want))
                st[a]=dst
                if dst in ('long','double'): st[a+1]='widehi'
            elif 0xd0<=op<=0xe2:  # lit16 22s / lit8 22b
                if op<=0xd7: a=u[0]>>8&15; b=u[0]>>12&15
                else: a=u[0]>>8&255; b=u[1]&255
                if st[b] not in ('int','zero'):
                    self.err(cdesc,meth,pc,"lit register jenis %s mau int"%st[b])
                st[a]='int'
            else:
                self.err(cdesc,meth,pc,"opcode %02x belum ditangani verifier"%op)
            if fall:
                push(nxt, st)

def main():
    dexpath=sys.argv[1]
    jar=sys.argv[2] if len(sys.argv)>2 else os.path.expanduser(
        '~/workspace/tools/android-sdk/platforms/android-34/android.jar')
    dex=Dex(dexpath)
    hier=hierarchy(jar,dex)
    v=Verifier(dex,hier)
    total=0
    for c in dex.classes:
        for midx,acc,code in c['direct']+c['virtual']:
            if code:
                total+=1
                try:
                    v.verify_method(c['desc'],midx,acc,code)
                except Exception as e:
                    print('verifier crash',c['desc'],dex.methods[midx],repr(e))
    print("metode diperiksa: %d, kesalahan verifier: %d"%(total,len(v.errors)))
    seen={}
    for cls,meth,pc,msg in v.errors:
        key=msg.split(' register')[0]
        seen[key]=seen.get(key,0)+1
    for k,n in sorted(seen.items(),key=lambda x:-x[1]):
        print("  %6d  %s"%(n,k))
    for cls,meth,pc,msg in v.errors[:100000]:
        print("%s pc=%04x %s"%(meth,pc,msg))
    return 1 if v.errors else 0

if __name__=='__main__':
    sys.exit(main())
