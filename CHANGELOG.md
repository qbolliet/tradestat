# Changelog

## [0.3.1](https://github.com/qbolliet/tradestat/compare/v0.3.0...v0.3.1) (2026-12-19)


### Documentation

* **finalisation:** record F-08 results and the actions before the acceptance run ([3bec90e](https://github.com/qbolliet/tradestat/commit/3bec90e6bedfa81148906dc91fd1a13bdc5cabf9))
* **finalisation:** record MF-00 results, Comtrade tiers and ArgoCD access ([45063c9](https://github.com/qbolliet/tradestat/commit/45063c98a0306409c7679851783a773939090b5a))
* **finalisation:** record MF-04 results, API v0.6.0 and host names ([a453fd4](https://github.com/qbolliet/tradestat/commit/a453fd4e82f9a546c443753e1d6fb96605c6fb5a))
* **finalisation:** record statflows v0.6.0 after F-01 and MF-01 ([2bf93f4](https://github.com/qbolliet/tradestat/commit/2bf93f4f5c24b00f7f5dddbf6931f842f40cb002))
* **refactoring:** replace the remaining steps with a faster path to production ([0e8d675](https://github.com/qbolliet/tradestat/commit/0e8d67599df81d5a0076db39d4f204e35e9b70d8))

## [0.3.0](https://github.com/qbolliet/tradestat/compare/v0.2.0...v0.3.0) (2026-12-16)


### Features

* **docs:** publish the methodology and API reference as a mkdocs site ([b88bd56](https://github.com/qbolliet/tradestat/commit/b88bd56f284a82595d93c4b78db3d69fd02b2cfc))
* **synthesis:** rank small groups with a group-relative SMAA depth ([57747b7](https://github.com/qbolliet/tradestat/commit/57747b7fb6076caeafcd966b91502250d6cabe34))


### Bug Fixes

* **synthesis:** validate SynthesisConfig on construction and make its defaults runnable ([9246ceb](https://github.com/qbolliet/tradestat/commit/9246ceb7ffcb51e6f144ee841422245d7b3aff79))


### Documentation

* **api:** fix docstrings rejected by the strict documentation build ([0000930](https://github.com/qbolliet/tradestat/commit/0000930637a5319ddfed0dfec0ad9fcdff16a6e8))
* **refactoring:** plan the review fixes and the post-switch evolutions ([d070be0](https://github.com/qbolliet/tradestat/commit/d070be08e68dee665f2beb2da679b518f706f51e))
* **refactoring:** record the creation of trade-analysis (R-10) ([7892580](https://github.com/qbolliet/tradestat/commit/7892580598cea28c7fbc1b6e37bfca902921d0fa))
* **revision:** drop the statflows alias and record the VQ-05 review ([4ed0343](https://github.com/qbolliet/tradestat/commit/4ed03433c4044fdba3a1ee3f28352aae1dac5d0f))
* **revision:** make E-04 add the SMAA module to the synthesis lock sources ([ded8eaf](https://github.com/qbolliet/tradestat/commit/ded8eafd31b1b621fb1da32af6e283d5f6a90aef))
* **revision:** record the SMAA fix and its adoption note (VD-08) ([00c1ae8](https://github.com/qbolliet/tradestat/commit/00c1ae84e4a9349a3cea5db98dc78dae906cae4a))
* **revision:** target dt-ducklake-manager 0.7.1 ([b6c2b30](https://github.com/qbolliet/tradestat/commit/b6c2b304d30a6a1b41aa0dc22eee0417e9154b1d))

## [0.2.0](https://github.com/qbolliet/tradestat/compare/v0.1.0...v0.2.0) (2026-12-07)


### ⚠ BREAKING CHANGES

* **repo:** the armature, kedro_pipeline and scripts packages and their entry points are no longer shipped. tradestat.tracking only keeps RunTracker, NullTracker, NULL_TRACKER, flatten_metrics and run_params. DuckLake writing now requires the ducklake extra.

### Documentation

* **readme:** document the methodology package ([8f2b7d8](https://github.com/qbolliet/tradestat/commit/8f2b7d84bfe7d14d7598eae765ed39e2eb293c58))
* **tradestat:** drop references to removed documents and tooling ([cc83b1c](https://github.com/qbolliet/tradestat/commit/cc83b1c0c16284b5488db6c6bf862dca46a24221))


### Code Refactoring

* **repo:** keep only the tradestat package ([a32c2d6](https://github.com/qbolliet/tradestat/commit/a32c2d6e360359fc6d6f1a095034854681afee51))
