# Changelog

## [0.2.1](https://github.com/qbolliet/tradestat/compare/v0.2.0...v0.2.1) (2026-12-09)


### Documentation

* **refactoring:** plan the review fixes and the post-switch evolutions ([d070be0](https://github.com/qbolliet/tradestat/commit/d070be08e68dee665f2beb2da679b518f706f51e))
* **refactoring:** record the creation of trade-analysis (R-10) ([7892580](https://github.com/qbolliet/tradestat/commit/7892580598cea28c7fbc1b6e37bfca902921d0fa))

## [0.2.0](https://github.com/qbolliet/tradestat/compare/v0.1.0...v0.2.0) (2026-12-07)


### ⚠ BREAKING CHANGES

* **repo:** the armature, kedro_pipeline and scripts packages and their entry points are no longer shipped. tradestat.tracking only keeps RunTracker, NullTracker, NULL_TRACKER, flatten_metrics and run_params. DuckLake writing now requires the ducklake extra.

### Documentation

* **readme:** document the methodology package ([8f2b7d8](https://github.com/qbolliet/tradestat/commit/8f2b7d84bfe7d14d7598eae765ed39e2eb293c58))
* **tradestat:** drop references to removed documents and tooling ([cc83b1c](https://github.com/qbolliet/tradestat/commit/cc83b1c0c16284b5488db6c6bf862dca46a24221))


### Code Refactoring

* **repo:** keep only the tradestat package ([a32c2d6](https://github.com/qbolliet/tradestat/commit/a32c2d6e360359fc6d6f1a095034854681afee51))
