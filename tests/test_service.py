from service import Service
from util.bfclf import BroadcastFrameContactlessFrontend


class FakeDevice:
    closed = False

    def close(self):
        self.closed = True


class FakeRepository:
    def get_reader_private_key(self):
        return b"\x01"


def test_run_closes_previous_device_before_reconnect():
    clf = BroadcastFrameContactlessFrontend(path="tty:USB0:pn532")
    old, new = FakeDevice(), FakeDevice()
    clf.device = old
    clf.open = lambda path: setattr(clf, "device", new)
    service = Service(clf, repository=FakeRepository())
    service._read_homekey = lambda: setattr(service, "_run_flag", False)

    service.run()

    assert old.closed
    assert clf.device is new
