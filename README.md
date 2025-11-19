# Napco iBridge Integration for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/release/tikotzky/napco-ibridge-hacs.svg)](https://github.com/tikotzky/napco-ibridge-hacs/releases)
[![License](https://img.shields.io/github/license/tikotzky/napco-ibridge-hacs.svg)](LICENSE)

A Home Assistant custom integration for Napco security panels via the iBridge protocol.

## Features

- **Full Alarm Control** - Arm (Away/Home/Night) and disarm your Napco panel
- **Real-time Status** - Live updates of panel state and display text
- **Auto-reconnection** - Automatically reconnects if connection is lost
- **Panel Discovery** - Automatic discovery of panels on your network
- **Configuration UI** - Easy setup through Home Assistant UI
- **Custom Services** - Send custom button sequences to your panel

## Supported Hardware

This integration works with Napco security panels that support the iBridge protocol, including:
- GEM-K1 keypads
- Other Napco panels with iBridge support

## Installation

### HACS (Recommended)

1. Open HACS in your Home Assistant instance
2. Click on "Integrations"
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add this repository URL: `https://github.com/tikotzky/napco-ibridge-hacs`
6. Select category: "Integration"
7. Click "Add"
8. Find "Napco iBridge" in the integration list
9. Click "Download"
10. Restart Home Assistant

### Manual Installation

1. Copy the `custom_components/napco_ibridge` directory to your Home Assistant `custom_components` directory
2. Restart Home Assistant

## Configuration

### UI Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **+ Add Integration**
3. Search for "Napco iBridge"
4. Enter your panel's IP address
5. Configure optional settings (status interval, reconnection settings)
6. Click **Submit**

### Finding Your Panel IP Address

You can find your panel's IP address by:
- Checking your router's DHCP client list
- Using the panel's built-in network settings menu
- Using a network scanning tool

It's recommended to assign a static IP address to your panel in your router's DHCP settings.

## Usage

### Alarm Control Panel

The integration creates an `alarm_control_panel` entity for your panel:

```yaml
# Example automation
automation:
  - alias: "Arm alarm at night"
    trigger:
      - platform: time
        at: "23:00:00"
    action:
      - service: alarm_control_panel.alarm_arm_night
        target:
          entity_id: alarm_control_panel.napco_panel_192_168_1_100
        data:
          code: "1234"  # Your alarm code
```

### Entity Attributes

The alarm panel entity provides additional attributes:
- `text_line1` - First line of panel display
- `text_line2` - Second line of panel display
- `raw_status` - Raw Napco status code
- `panel_data` - Complete panel data (LEDs, zones, etc.)
- `connection_state` - Current connection state
- `panel_available` - Panel availability status

### Custom Services

#### Send Button Sequence

Send a custom sequence of buttons to your panel:

```yaml
service: napco_ibridge.send_buttons
target:
  entity_id: alarm_control_panel.napco_panel_192_168_1_100
data:
  buttons: [1, 2, 3, 4, -128]  # Code 1234 + Enter
```

Button codes are available in the [napco-ibridge Python library documentation](https://github.com/tikotzky/napco-ibridge-python#available-button-codes).

### Arm Modes

The integration supports three arm modes:

- **Arm Away** - Arms all zones (equivalent to Instant Away button)
- **Arm Home** - Arms perimeter zones only (equivalent to Interior Stay button)
- **Arm Night** - Night mode (equivalent to Interior Stay Long button)

You can arm without a code if your panel is configured to allow it, or provide a code for additional security.

## Advanced Configuration

### Options

After adding the integration, you can configure additional options:

1. Go to **Settings** → **Devices & Services**
2. Find the Napco iBridge integration
3. Click **Configure**

Available options:
- **Status Update Interval** - How often to poll panel (default: 1.0 seconds)
- **Auto Reconnect** - Enable automatic reconnection (default: enabled)
- **Max Reconnect Attempts** - Maximum reconnection attempts, 0 = unlimited (default: 0)
- **Reconnect Interval** - Initial reconnection delay in seconds (default: 1.0)
- **Max Reconnect Interval** - Maximum reconnection delay in seconds (default: 60.0)
- **Connection Timeout** - Connection timeout in seconds (default: 30.0)

## Troubleshooting

### Integration won't connect

1. Verify your panel's IP address is correct
2. Ensure your Home Assistant instance can reach the panel (same network/VLAN)
3. Check that port 8000 (TCP) is not blocked by a firewall
4. Try manually connecting using the [napco-ibridge Python library](https://pypi.org/project/napco-ibridge/) to verify connectivity

### Panel keeps disconnecting

1. Ensure your panel has a stable network connection
2. Consider assigning a static IP to your panel
3. Increase the connection timeout in the integration options
4. Check Home Assistant logs for error messages

### Buttons not working

1. Verify the button codes are correct for your panel model
2. Check that your panel accepts the button sequence you're sending
3. Ensure you're providing a code when required

## Debugging

To enable debug logging for this integration:

```yaml
logger:
  default: info
  logs:
    custom_components.napco_ibridge: debug
    napco_ibridge: debug
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues, questions, or contributions, please visit:
- [GitHub Issues](https://github.com/tikotzky/napco-ibridge-hacs/issues)
- [Home Assistant Community](https://community.home-assistant.io/)

## Related Projects

- [napco-ibridge Python Library](https://github.com/tikotzky/napco-ibridge-python) - The underlying Python library

## License

MIT License - see [LICENSE](LICENSE) file for details
