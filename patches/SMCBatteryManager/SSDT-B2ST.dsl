DefinitionBlock ("", "SSDT", 2, "BOOK1", "QP114B2", 1)
{
    External (\_SB.BAT2, DeviceObj)
    External (\_SB.BAT2.X2ST, MethodObj)
    Scope (\_SB.BAT2)
    {
        Method (_STA, 0, NotSerialized)
        {
            Local0 = X2ST ()
            // Keep an empty slot enumerable for the macOS driver. Bit 4 stays clear.
            If (LEqual (Local0, Zero))
            {
                If (_OSI ("Darwin")) { Return (0x0F) }
            }
            Return (Local0)
        }
    }
}
