import argparse
from datetime import UTC, datetime, timedelta

from quanthq.data.ingestion_service import IngestionService
from quanthq.data.symbol_service import SymbolService
from quanthq.database.models import Timeframe, Universe
from quanthq.database.session import get_session_factory


def _parse_timeframe(value: str) -> Timeframe:
    mapping = {"D": Timeframe.D, "4H": Timeframe.H4, "1H": Timeframe.H1, "15M": Timeframe.M15}
    if value not in mapping:
        raise argparse.ArgumentTypeError(f"Invalid timeframe: {value}")
    return mapping[value]


def _parse_universe(value: str) -> Universe:
    try:
        return Universe(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid universe: {value}") from exc


def cmd_seed(args: argparse.Namespace) -> None:
    session = get_session_factory()()
    try:
        service = SymbolService(session)
        count = service.seed_universe(args.universe)
        print(f"Seeded {count} symbols for {args.universe.value}")
    finally:
        session.close()


def cmd_ingest(args: argparse.Namespace) -> None:
    session = get_session_factory()()
    try:
        service = IngestionService(session)
        end = datetime.now(UTC)
        start = end - timedelta(days=args.days)

        if args.ticker:
            result = service.ingest_symbol(args.ticker, args.timeframe, start, end)
            msg = (
                f"{result.symbol} {result.timeframe.value}: "
                f"{result.status.value} ({result.rows_inserted} rows)"
            )
            print(msg)
            if result.error_message:
                print(f"  Error: {result.error_message}")
        else:
            results = service.ingest_universe(args.universe, args.timeframe, start, end)
            success = sum(1 for r in results if r.status.value == "SUCCESS")
            print(f"Ingested {success}/{len(results)} symbols for {args.universe.value}")
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="QuantHQ data CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    seed_parser = subparsers.add_parser("seed", help="Seed symbol universe")
    seed_parser.add_argument("--universe", type=_parse_universe, required=True)
    seed_parser.set_defaults(func=cmd_seed)

    ingest_parser = subparsers.add_parser("ingest", help="Ingest market data")
    ingest_parser.add_argument("--universe", type=_parse_universe, default=Universe.NIFTY50)
    ingest_parser.add_argument("--ticker", type=str, default=None)
    ingest_parser.add_argument("--timeframe", type=_parse_timeframe, default=Timeframe.D)
    ingest_parser.add_argument("--days", type=int, default=365)
    ingest_parser.set_defaults(func=cmd_ingest)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
