"""Engineering candidates for controlled small-model generation, never confirmed causes."""
OPTIONS={
 "REQ":(
    ["Stale service-tool DID mapping","Incorrect variant selection in the tool","Outdated identifier table"],
    ["A cached operation may have queued a different request","A trace-to-operation association may be wrong"],
    "The ECU response to a different DID cannot establish support for the required DID.",
    "Compare the loaded mapping revision, operation correlation ID and outgoing request bytes."),
 "RES":(
    ["Session preconditions may be unmet","The ECU support matrix may exclude this variant","The controller may reject the active session"],
    ["A gateway may have routed the read to a different ECU","A tool connection may have selected the wrong target"],
    "The observed request uses the expected identifier. Capture the session and routing context.",
    "Compare the captured session type and support matrix with the destination address and routing log."),
 "TIME":(
    ["Delayed controller processing","Transport queue latency","A delayed gateway response"],
    ["The capture clock may be skewed","The recorder may have buffered the receive event"],
    "A single clock cannot distinguish processing delays from acquisition issues.",
    "Compare synchronized ECU and gateway timestamps against the capture clock."),
 "UI":(
    ["Incorrect display scaling","The decoder may apply an outdated conversion","A unit formatting defect"],
    ["The UI may show a cached read","The display may be associated with the wrong frame"],
    "The incoming byte was decoded. A presentation mismatch alone does not identify a physical fault.",
    "Compare the decoder output, display timestamp and operation ID over two distinct readings.")}
