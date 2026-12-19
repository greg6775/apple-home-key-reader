from types import SimpleNamespace

from service import Service
from util.bfclf import BroadcastFrameContactlessFrontend


class FakePort:
    closed = False

    def close(self):
        self.closed = True


class FakeRepository:
    def get_reader_private_key(self):
        return b"\x01"


def test_run_closes_previous_port_before_reconnect():
    clf = BroadcastFrameContactlessFrontend(path="tty:USB0:pn532")
    port = FakePort()
    # Shaped like nfcpy's pn53x device -> chipset -> TTY transport -> pyserial port
    clf.device = SimpleNamespace(chipset=SimpleNamespace(transport=SimpleNamespace(tty=port)))
    new = object()
    clf.open = lambda path: setattr(clf, "device", new)
    service = Service(clf, repository=FakeRepository())
    service._read_homekey = lambda: setattr(service, "_run_flag", False)

    service.run()

    assert port.closed
    assert clf.device is new
