import pytest
from parser import ProtocolError
from build_frame import build_frame
from stream import create_stream

def test_byte_to_byte():
    data = build_frame(1,1,3,b"\x00\x00\x00\x01")+build_frame(2,1,6,b"\x00\x00\x13\x88")
    feed = create_stream()
    got = []
    for i in range(len(data)):
        got += feed(data[i:i+1])
    assert len(got)==2
    assert got[0]["tid"]==1
    assert got[1]["tid"]==2

def test_half_then_rest():
    data = build_frame(1,1,3,b"\x00\x00\x00\x01")
    feed = create_stream()
    got1 = feed(data[:5])
    got2 = feed(data[5:])
    assert len(got1)==0
    assert len(got2)==1

def test_bad_protocol_raise():
    with pytest.raises(ProtocolError):
        data=build_frame(1,1,3,pid=1)
        feed=create_stream()
        got=feed(data)

REAL=build_frame(2,1,6,b"\x00\x00\x13\x88")

def make_data(k):
    return build_frame(1,1,3,b"\x00\x00\x00\x01",length=6+k)+REAL

@pytest.mark.parametrize("k,expect",[
    (0,"two_frames"),
    (1,"protocol_error"),
    (2,"protocol_error"),
    (4,"protocol_error"),
    (5,"leftover"),
    (11,"leftover"),
    (12,"swallowed"),
    (13,"waiting"),
])
def test_length_lie(k,expect):
    feed = create_stream()
    data = make_data(k)

    if expect=="two_frames":
        frames = feed(data)
        assert len(frames)==2
        assert frames[0]["tid"]==1
        assert frames[1]["tid"]==2

    elif expect=="protocol_error":
        with pytest.raises(ProtocolError):
            feed(data)

    elif expect=="leftover":
        frames = feed(data)
        assert len(frames)==1
        assert frames[0]["tid"]==1
        assert frames[0]["length"]==6+k
        with pytest.raises(ProtocolError):
            feed(b"\x00"*8)

    elif expect=="swallowed":
        frames = feed(data)
        assert len(frames)==1
        assert frames[0]["length"]==6+k

    elif expect=="waiting":
        assert feed(data)==[]
        frames = feed(b"\x00")
        assert len(frames)==1
        assert frames[0]["length"]==6+k

    else:
        pytest.fail(f"unknown expected outcome: {expect}")