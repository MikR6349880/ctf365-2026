using System;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;

public static class _0x7F2A
{
	public static void _0x9C(byte[] _0x1aB, byte[] _0x4dE, byte _0x7f)
	{
		//IL_0053: Unknown result type (might be due to invalid IL or missing references)
		//IL_0058: Unknown result type (might be due to invalid IL or missing references)
		byte[] array = new byte[6];
		RuntimeHelpers.InitializeArray((global::System.Array)array, (RuntimeFieldHandle)/*OpCode not supported: LdMemberToken*/);
		byte[] localSignature = array;
		int num = 4;
		DynamicMethod val = new DynamicMethod("m_0x88F1", typeof(void), new global::System.Type[2]
		{
			typeof(byte[]),
			typeof(byte)
		}, typeof(_0x7F2A).get_Module(), true);
		DynamicILInfo dynamicILInfo = val.GetDynamicILInfo();
		dynamicILInfo.SetLocalSignature(localSignature);
		dynamicILInfo.SetCode(_0x1aB, num);
		((Action<byte[], byte>)(object)((MethodInfo)val).CreateDelegate(typeof(Action<byte[], byte>))).Invoke(_0x4dE, _0x7f);
	}
}
