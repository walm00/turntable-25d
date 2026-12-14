Turntable.register({
  "version": 1,
  "tier": "minimum",
  "directions": 4,
  "size": 128,
  "pitch": 15,
  "span": 3.8,
  "center": 1.42,
  "anchor": [
    0.5,
    0.8609512298238098
  ],
  "clips": {
    "walk": {
      "range": [
        0,
        48
      ],
      "seconds": 1,
      "loop": true,
      "stride": 1.76,
      "count": 8,
      "cols": 8,
      "rows": 1,
      "events": [
        {
          "name": "step",
          "at": 0.0
        },
        {
          "name": "step",
          "at": 0.5
        }
      ]
    },
    "idle": {
      "range": [
        48,
        96
      ],
      "seconds": 1,
      "loop": true,
      "rate": 0.5,
      "count": 4,
      "cols": 4,
      "rows": 1
    },
    "wave": {
      "range": [
        96,
        144
      ],
      "seconds": 1,
      "loop": false,
      "still": 0.48,
      "count": 8,
      "cols": 8,
      "rows": 1,
      "events": [
        {
          "name": "hello",
          "at": 0.5
        }
      ]
    }
  },
  "pad": 2,
  "snapshots": 80,
  "bytes": 210688,
  "decoded": 5575680,
  "largest": 557568,
  "sha256": {
    "idle-0.webp": "397e4a19619fcd3f86677404bd654218f115f10bba8ea6304993bde177fa7e85",
    "idle-1.webp": "f48e4fe917cd404dfa8ab45b2fa7fe0b5f8e6f34506cc9bbb98f02e371aff67a",
    "idle-2.webp": "babff0fa047b9825944051d9c928a575da4595649c743d23538e35b4a53ab952",
    "idle-3.webp": "640111c32381c3635a8d741c644bf1c80749301e0686d66aa9ed6ba5ba935224",
    "walk-0.webp": "0b8968a84f76aa5005fa1cb752f5d602de4e9188f1f5aebfa739d634a7111051",
    "walk-1.webp": "14cfcf058b00bcacf911b92d74c021ebb933cccd818686157d8822034c6c6093",
    "walk-2.webp": "b2202c91e8fa983cbb4fa67008af7d1278cde5d2f7989e2d3b53681d262085f9",
    "walk-3.webp": "a5177e7d2421633d523ca01895692cd03b35b5777a6fb2294d87c9b225b91220",
    "wave-0.webp": "b3a348e13b6ebb8bb888fac0d16b0460a2511ee932f0b344cbf8f630c38d26f7",
    "wave-1.webp": "d0b8af6a015075bcecc77f679e185a52623f13ef3208772516483b7baea0c544",
    "wave-2.webp": "5f6a6a15dbc3d205e8fc5032104403eb59a4c7473986e7ac2bfb8d045ae8ca55",
    "wave-3.webp": "d1e6442950ad93347d4304af41ee59dc8d5fa3eb2c7fbfdd46df2bd1835e0ae8"
  }
});
