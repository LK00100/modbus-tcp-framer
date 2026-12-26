from parser import parse_frame, split_frames, ProtocolError

def create_stream():
    buf = bytearray() #类似工厂模式，外部函数定义类，内部函数定义接口

    def feed(chunk):
        buf.extend(chunk)
        spans, tail=split_frames(buf)
        frames=[parse_frame(buf[s:e]) for s,e in spans]
        del buf[:tail]
        return frames
    return feed