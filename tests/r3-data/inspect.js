// Import/API/SDK/executable inspection only; no credential or client constructors.
import native from 'k6/x/kaasr3data';
for(const name of ['identity','start','openEvidence','persistEvidence','produceBatch','consumeAny','positions','closeAll','closeEvidence','finishRun','snapshot'])if(typeof native[name]!=='function')throw Error('r304_native_api_missing');
const identity=native.identity();
if(identity.ok!==true||identity.mapping_id!=='KAAS_R3_DATA_CONFLUENT_2_14_V2'||identity.native_version!=='2.14.0')throw Error('r304_native_build_mismatch');
export const options={vus:1,iterations:1};
export default function(){throw Error('r304_inspect_is_not_a_client_test');}
