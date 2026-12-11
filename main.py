from core.otel import Otel
from core.veri_deposu import VeriDeposu


def main():
    depo = VeriDeposu()
    otel = Otel(depo)
    print(f"{len(otel.odalar)} oda, {len(otel.rezervasyonlar)} rezervasyon")


if __name__ == "__main__":
    main()
