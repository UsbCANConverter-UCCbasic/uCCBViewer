# uCCBViewer

[![Latest release](https://img.shields.io/github/v/release/UsbCANConverter-UCCbasic/uCCBViewer)](https://github.com/UsbCANConverter-UCCbasic/uCCBViewer/releases)
[![Product page](https://img.shields.io/badge/docs-ucandevices.github.io-1f6feb)](https://ucandevices.github.io/uccb.html)

PC tools for uCAN USB converters, in two flavours:

- **Java viewer** (this folder) – monitor, filter, send and log CAN frames with the [USB CAN Converter (UCCB)](https://ucandevices.github.io/uccb.html). Runs on Windows, Linux and macOS.
- **Python LIN viewer** ([`python/`](python/)) – trace, monitor and schedule LIN frames with the [USB LIN Converter (uLC)](https://ucandevices.github.io/ulc.html). Ready-made Windows and Linux builds are on the [Releases](https://github.com/UsbCANConverter-UCCbasic/uCCBViewer/releases) page.

Both speak the SLCAN serial protocol. Hardware and firmware: [UCCBEmbedded](https://github.com/UsbCANConverter-UCCbasic/UCCBEmbedded) · [LinUSBConverter](https://github.com/uCAN-LIN/LinUSBConverter). Where to buy: [ucandevices.github.io/buy.html](https://ucandevices.github.io/buy.html).

## Java viewer
Java application for monitoring, filtering and sending CAN frames with the UsbCANConverterBasic (UCCB). It uses the Java [uCCBlib](https://github.com/UsbCANConverter-UCCbasic/uCCBlib) for communication.
### Build
The whole project can be imported into NetBeans (or built with Ant from `build.xml`). 
To merge output to one file, change all lib jar to zip. Copy all expect META-INF. Extract uCCBViewer.zip. Remove Class-Path and XComment lines from MANIFEST.MF from META-INF folder. Zip it. Rename to jar.  
### Usage
Runs on Windows, Linux and macOS with Java installed. 
## License
uCCBlib is free software: you can redistribute it and/or modify it under the terms of the GNU Lesser General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. uCCBlib is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public License for more details. 

Program is based on USBtinViewer.
