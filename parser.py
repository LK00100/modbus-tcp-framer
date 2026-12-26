class IncompleteFrame(Exception):
    #数据不够
    pass
class ProtocolError(Exception):
    #错包
    pass
def split_frames(data):
    #返回 (spans, tail)。spans=[(start,end),...]，tail=未成帧数据的起点
    spans = []
    start = 0
    while start < len(data):
        if len(data) - start < 8:
            return spans, start # 等待：头都不够
        pid = int.from_bytes(data[start+2:start+4], "big")
        if pid != 0:
            raise ProtocolError(f"非ModBus帧")
        length = int.from_bytes(data[start+4:start+6], "big")
        if length <2 or length > 254:
            raise ProtocolError(f"帧长度非法")
        total = length + 6
        if len(data) - start < total:
            return spans, start                      # 等待：帧没到齐
        spans.append((start, start + total))
        start += total
    return spans, start

def parse_frame(frame):
    return {"tid": int.from_bytes(frame[0:2], "big"), "pid": int.from_bytes(frame[2:4], "big"), "length": int.from_bytes(frame[4:6], "big"), "uid": int.from_bytes(frame[6:7], "big"), "fc": int.from_bytes(frame[7:8], "big")}

def parse_frames(data):
    spans, tail = split_frames(data)
    if tail != len(data):
        raise IncompleteFrame(f"尾部 {len(data) - tail} 字节不成帧")
    return [parse_frame(data[s:e]) for s, e in spans]