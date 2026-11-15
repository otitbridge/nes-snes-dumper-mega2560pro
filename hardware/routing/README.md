# C85 routing inputs and reproduction

The final board is `../schematic/sfc_dumper.kicad_pcb`. Files in this folder are routing inputs, not manufacturing deliverables.

- `placement_before_routing.kicad_pcb`: original C85 before capacitor moves and planes.
- `prepared.kicad_pcb`: C1/C2 moved, GND planes added, before routing.
- `sfc_dumper.dsn`: exported routing problem, including clearances and mounting keepouts.
- `sfc_dumper.ses`: Freerouting result before KiCad width/field fixes and GND stitching.

Used [Freerouting v2.5.0](https://github.com/freerouting/freerouting/releases/tag/v2.5.0), Java build, with [official CLI options](https://github.com/freerouting/freerouting/blob/v2.5.0/docs/command_line_arguments.md). The native build failed internally; no native result was used. Java runtime: Temurin 25.0.5+8, temporary download, no system Java replacement. Router ran locally with analytics disabled and API server disabled; PCB was not uploaded.

Routing command (replace tool paths with installed locations):

```sh
java -Djava.awt.headless=true -Xmx4g -jar freerouting.jar \
  -de hardware/routing/sfc_dumper.dsn -do hardware/routing/sfc_dumper.ses \
  -da -mp 30 -mt 2 --gui.enabled=false --api_server.enabled=false \
  --user_data_path=/private/tmp/sfc-freerouting/config \
  --router.layers.routable=true,false,false,true
```

Run `scripts/route_pcb.py import`, `finish`, then `stitch` with KiCad's bundled Python. **Import overwrites the current routed board**; only reproduce deliberately from the saved input. `prepare` refuses a routed board. `finish` synchronizes library IDs/hidden fields and fixes neckdown widths. `stitch` adds nearby GND vias with geometric collision checks; always run KiCad DRC afterwards.

Validation: KiCad CLI `pcb drc --schematic-parity --exit-code-violations --format json`, then bundled Python `scripts/validate_routed_pcb.py`. Preserve the reviewed `.kicad_pro`; importing a temporary board must not replace its design rules with defaults. SVG exports only; no PNG generation.
