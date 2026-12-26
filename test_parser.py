import pytest
from parser import parse_frames, IncompleteFrame, ProtocolError
from build_frame import build_frame

def test_two_frames():
	frames = parse_frames(build_frame(1,1,3,) + build_frame(2,1,6))
	assert len(frames)==2
	assert frames[0]["fc"]==3
	assert frames[1]["fc"]==6

def test_length_too_small():
	with pytest.raises(ProtocolError):
		parse_frames(build_frame(1,1,3,length = 1 ))

def test_single_frame():
	frames=parse_frames(build_frame(2,1,6))
	assert len(frames)==1
	assert frames[0]["tid"]==2
	assert frames[0]["fc"]==6

def test_incomplete_frame():
	normal=build_frame(2,1,3)
	with pytest.raises(IncompleteFrame):
		parse_frames(normal[:6])

def test_bad_protocol_id():
	with pytest.raises(ProtocolError):
		parse_frames(build_frame(2,1,3,pid = 1))

def test_empty():
	assert parse_frames(b"")==[]

def test_error_length():
	with pytest.raises(IncompleteFrame):
		parse_frames(build_frame(1,1,3,b"\x00\x00\x00\x01",length=100))

def test_normal_frame():
	frames = parse_frames(build_frame(1,1,3,(2).to_bytes(1,"big")+(100).to_bytes(2,"big")))
	assert len(frames) == 1
	assert frames[0]["fc"] == 3