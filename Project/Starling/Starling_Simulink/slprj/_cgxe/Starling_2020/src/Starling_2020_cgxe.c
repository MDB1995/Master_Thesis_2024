/* Include files */

#include "Starling_2020_cgxe.h"
#include "m_oWimVkY7aqghsjjpPwpaX.h"

unsigned int cgxe_Starling_2020_method_dispatcher(SimStruct* S, int_T method,
  void* data)
{
  if (ssGetChecksum0(S) == 3897397136 &&
      ssGetChecksum1(S) == 3666165956 &&
      ssGetChecksum2(S) == 1936546326 &&
      ssGetChecksum3(S) == 4214177452) {
    method_dispatcher_oWimVkY7aqghsjjpPwpaX(S, method, data);
    return 1;
  }

  return 0;
}
