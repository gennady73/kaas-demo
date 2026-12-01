#!/usr/bin/env python3
"""Pure Kafka fetch-quota feasibility check; no cluster, credentials or mutations."""

def integer(value,minimum=1):
 if type(value)is not int or value<minimum:raise ValueError('positive_integer_required')
 return value

def assess(consumer_byte_rate,window_samples,window_seconds,maximum_value_bytes=2097152,response_overhead_bytes=65536):
 rate=integer(consumer_byte_rate);samples=integer(window_samples,2);seconds=integer(window_seconds);value=integer(maximum_value_bytes);overhead=integer(response_overhead_bytes)
 span=(samples-1)*seconds;capacity=rate*span;required=value+overhead
 return {'schema':'r3-payload-quota-envelope/v1','consumer_byte_rate':rate,'window_samples':samples,'window_seconds':seconds,'effective_span_seconds':span,'maximum_value_bytes':value,'response_overhead_allowance_bytes':overhead,'required_response_bytes':required,'maximum_quota_window_bytes':capacity,'minimum_integer_rate_with_allowance':required//span+1,'response_fits_quota_window':required<capacity,'capacity_alone_is_live_proof':False}
