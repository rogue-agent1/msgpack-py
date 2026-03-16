#!/usr/bin/env python3
"""MessagePack encoder/decoder (subset)."""
import struct,argparse,json
def pack(obj):
    if obj is None: return b"\xc0"
    if isinstance(obj,bool): return b"\xc3" if obj else b"\xc2"
    if isinstance(obj,int):
        if 0<=obj<128: return bytes([obj])
        if -32<=obj<0: return struct.pack("b",obj)
        if 0<=obj<256: return b"\xcc"+bytes([obj])
        if 0<=obj<65536: return b"\xcd"+struct.pack(">H",obj)
        return b"\xce"+struct.pack(">I",obj)
    if isinstance(obj,str):
        b=obj.encode()
        if len(b)<32: return bytes([0xa0|len(b)])+b
        return b"\xd9"+bytes([len(b)])+b
    if isinstance(obj,list):
        if len(obj)<16: r=bytes([0x90|len(obj)])
        else: r=b"\xdc"+struct.pack(">H",len(obj))
        for item in obj: r+=pack(item)
        return r
    if isinstance(obj,dict):
        if len(obj)<16: r=bytes([0x80|len(obj)])
        else: r=b"\xde"+struct.pack(">H",len(obj))
        for k,v in obj.items(): r+=pack(k)+pack(v)
        return r
    return b""
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="cmd")
    a=sub.add_parser("encode");a.add_argument("json_str")
    a=sub.add_parser("size");a.add_argument("json_str")
    args=p.parse_args()
    if args.cmd=="encode":
        data=json.loads(args.json_str);packed=pack(data)
        print(f"Hex: {packed.hex()}");print(f"Size: {len(packed)} bytes (JSON: {len(args.json_str)} bytes)")
    elif args.cmd=="size":
        data=json.loads(args.json_str);packed=pack(data)
        ratio=len(packed)/len(args.json_str)
        print(f"JSON: {len(args.json_str)} bytes → MsgPack: {len(packed)} bytes ({ratio:.0%})")
if __name__=="__main__": main()
