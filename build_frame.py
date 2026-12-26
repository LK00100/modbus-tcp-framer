def build_frame(tid, uid, fc, data = b"", pid = 0,length = None):
	if length is None:
		length = 2 + len(data)
	return (
		tid.to_bytes(2, "big")
		+pid.to_bytes(2, "big")
		+length.to_bytes(2, "big")
		+uid.to_bytes(1, "big")
		+fc.to_bytes(1, "big")
		+data
	)