# Wiring (draft, not yet built)
- DO probe, pH electrode and temperature probe each go to their own interface; the pH channel may need a signal isolator if the bench test shows the pH reading jumping when the DO probe touches the water.
- Camera and white LED ring sit inside a closed dark cup holder, so room light cannot change the colour reading.
- Pond bank: ESP32-S3 with a 20 W solar panel and a 3.2 V 6 Ah LiFePO4 battery and a proper charge controller. Indoor tank: Raspberry Pi Zero 2 W on a 12 V supply.
- Log DO, pH and temperature every 5 to 15 minutes. Photograph the test cup once or twice a day, 1 to 2 hours after peak feeding.
Keep mains power out of the water. Have a qualified person do any mains wiring.
