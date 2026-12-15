"""Account for one qualified recipient's serial read-only source leases."""


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def fixed_hex(text, width):
    return type(text) is str and len(text) == width and all(c in "0123456789abcdef" for c in text)


class IssuerSerialWindow:
    """Use only prebound source originals, an admitted recipient and a private reply lane."""

    def __init__(self, sources, *, verify_recipient, verify_source, duplicate_readonly, confirm_retired, write_reply):
        require(type(sources) is tuple and 0 < len(sources) < 2**32, "R56_ISSUER_SOURCE_WINDOW")
        handles, rows = zip(*sources, strict=True)
        require(len(set(handles)) == len(handles) and
                all(type(h) is int and 0 < h < 2**64 for h in handles), "R56_ISSUER_SOURCE_HANDLES")
        require(all(type(row) is dict and set(row) == {"path","identity","bytes","sha256"}
                    and fixed_hex(row["identity"],48) and fixed_hex(row["sha256"],64)
                    and type(row["path"]) is str and len(row["path"]) > 0
                    and type(row["bytes"]) is int and row["bytes"] > 0 for row in rows),
                "R56_ISSUER_FIXED_SCOPE")
        require(len({row["identity"] for row in rows}) == len(rows), "R56_ISSUER_SOURCE_ALIAS")
        self.sources = tuple((handle,row.copy()) for handle,row in sources)
        self.verify_recipient, self.verify_source = verify_recipient, verify_source
        self.duplicate_readonly, self.confirm_retired = duplicate_readonly, confirm_retired
        self.write_reply = write_reply
        self.state = "AWAITING_REQUEST"
        self.completed = 0
        self.duplicate_calls = 0
        self.outstanding = None

    def handle_request(self, packet):
        require(self.state in ("AWAITING_REQUEST","AWAITING_CLOSE"), "R56_ISSUER_WINDOW_ALREADY_SPENT")
        expected_state,self.state=self.state,"UNKNOWN_NO_RETRY"
        require(type(packet) is bytes and len(packet)==5, "R56_ISSUER_REQUEST_WIDTH")
        ordinal=int.from_bytes(packet[1:],"little")
        require(ordinal==self.completed+1 and ordinal<=len(self.sources),"R56_ISSUER_ORDINAL")
        if expected_state=="AWAITING_REQUEST":
            require(packet[:1]==b"N" and self.outstanding is None,"R56_ISSUER_NEXT_REQUEST_ORDER")
            handle,row=self.sources[ordinal-1]
            require(self.verify_recipient() is True and self.verify_source(handle,row.copy()) is True,
                    "R56_ISSUER_ORIGINAL_BEFORE_DUPLICATE")
            self.outstanding={"ordinal":ordinal,"identity":row["identity"],"copy":None}
            self.duplicate_calls+=1
            copy=self.duplicate_readonly(handle)
            require(type(copy) is int and 0<copy<2**64,"R56_ISSUER_COPY_RETURN_UNKNOWN")
            self.outstanding["copy"]=copy
            require(self.verify_recipient() is True,"R56_ISSUER_ORIGINAL_BEFORE_REPLY")
            require(self.write_reply(ordinal.to_bytes(4,"little")+copy.to_bytes(8,"little")) is True,
                    "R56_ISSUER_REPLY_RETURN_UNKNOWN")
            self.state="AWAITING_CLOSE"
            return
        pending=self.outstanding
        require(packet[:1]==b"C" and pending is not None and pending["ordinal"]==ordinal,
                "R56_ISSUER_CLOSE_REQUEST_ORDER")
        source, _ = self.sources[ordinal-1]
        require(self.verify_recipient() is True and self.confirm_retired(source, pending["copy"]) is True,
                "R56_ISSUER_REMOTE_CLOSE_UNCONFIRMED")
        require(self.verify_recipient() is True, "R56_ISSUER_RECIPIENT_AFTER_CLOSE_UNCONFIRMED")
        self.outstanding=None
        self.completed+=1
        self.state="ALL_LEASES_RELEASED" if self.completed==len(self.sources) else "AWAITING_REQUEST"

    def observation(self):
        pending=None
        if self.outstanding is not None:
            row=self.outstanding
            pending={"ordinal":row["ordinal"],"identity":row["identity"],"copy_returned":row["copy"] is not None}
        return {"state":self.state,"completed":self.completed,"duplicate_calls":self.duplicate_calls,
                "outstanding":pending}
