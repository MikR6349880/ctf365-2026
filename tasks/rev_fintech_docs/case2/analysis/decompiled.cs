using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using System.Runtime.Versioning;
using System.Security.Cryptography;
using System.Threading.Tasks;

[assembly: CompilationRelaxations(8)]
[assembly: RuntimeCompatibility(WrapNonExceptionThrows = true)]
[assembly: Debuggable(/*Could not decode attribute arguments.*/)]
[assembly: TargetFramework(".NETCoreApp,Version=v8.0", FrameworkDisplayName = ".NET 8.0")]
[assembly: AssemblyCompany("АО «УралоБанк»")]
[assembly: AssemblyConfiguration("Release")]
[assembly: AssemblyCopyright("© 2026 АО «УралоБанк». Все права защищены.")]
[assembly: AssemblyDescription("Описание финансовых технологий банковских счетов АО «УралоБанк»")]
[assembly: AssemblyFileVersion("1.3.3.7")]
[assembly: AssemblyInformationalVersion("1.0.0")]
[assembly: AssemblyProduct("УралоБанк Онлайн")]
[assembly: AssemblyTitle("UraloBank")]
[assembly: AssemblyVersion("1.3.3.7")]
[module: RefSafetyRules(11)]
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
internal class Program
{
	private static readonly byte[] _0xAA1;

	private static readonly byte[] _0xBB2;

	private static readonly byte[] _0xCC_k;

	static Program()
	{
		byte[] array = new byte[16];
		RuntimeHelpers.InitializeArray((global::System.Array)array, (RuntimeFieldHandle)/*OpCode not supported: LdMemberToken*/);
		_0xAA1 = array;
		byte[] array2 = new byte[16];
		RuntimeHelpers.InitializeArray((global::System.Array)array2, (RuntimeFieldHandle)/*OpCode not supported: LdMemberToken*/);
		_0xBB2 = array2;
		_0xCC_k = new byte[_0xAA1.Length + _0xBB2.Length];
		Buffer.BlockCopy((global::System.Array)_0xAA1, 0, (global::System.Array)_0xCC_k, 0, _0xAA1.Length);
		Buffer.BlockCopy((global::System.Array)_0xBB2, 0, (global::System.Array)_0xCC_k, _0xAA1.Length, _0xBB2.Length);
	}

	[AsyncStateMachine(typeof(<Main>d__4))]
	private static global::System.Threading.Tasks.Task Main()
	{
		//IL_0002: Unknown result type (might be due to invalid IL or missing references)
		//IL_0007: Unknown result type (might be due to invalid IL or missing references)
		<Main>d__4 <Main>d__ = default(<Main>d__4);
		<Main>d__.<>t__builder = AsyncTaskMethodBuilder.Create();
		<Main>d__.<>1__state = -1;
		((AsyncTaskMethodBuilder)(ref <Main>d__.<>t__builder)).Start<<Main>d__4>(ref <Main>d__);
		return ((AsyncTaskMethodBuilder)(ref <Main>d__.<>t__builder)).get_Task();
	}

	private static byte[] _0xDF(byte[] _0x_c, byte[] _0x_k, byte[] _0x_v)
	{
		//IL_0035: Unknown result type (might be due to invalid IL or missing references)
		//IL_003b: Expected O, but got Unknown
		//IL_003e: Unknown result type (might be due to invalid IL or missing references)
		//IL_0044: Expected O, but got Unknown
		//IL_0044: Unknown result type (might be due to invalid IL or missing references)
		//IL_004b: Expected O, but got Unknown
		Aes val = Aes.Create();
		try
		{
			((SymmetricAlgorithm)val).set_KeySize(256);
			((SymmetricAlgorithm)val).set_Key(_0x_k);
			((SymmetricAlgorithm)val).set_IV(_0x_v);
			((SymmetricAlgorithm)val).set_Mode((CipherMode)1);
			((SymmetricAlgorithm)val).set_Padding((PaddingMode)2);
			ICryptoTransform val2 = ((SymmetricAlgorithm)val).CreateDecryptor();
			try
			{
				MemoryStream val3 = new MemoryStream(_0x_c);
				try
				{
					CryptoStream val4 = new CryptoStream((Stream)(object)val3, val2, (CryptoStreamMode)0);
					try
					{
						MemoryStream val5 = new MemoryStream();
						try
						{
							((Stream)val4).CopyTo((Stream)(object)val5);
							return val5.ToArray();
						}
						finally
						{
							((global::System.IDisposable)val5)?.Dispose();
						}
					}
					finally
					{
						((global::System.IDisposable)val4)?.Dispose();
					}
				}
				finally
				{
					((global::System.IDisposable)val3)?.Dispose();
				}
			}
			finally
			{
				((global::System.IDisposable)val2)?.Dispose();
			}
		}
		finally
		{
			((global::System.IDisposable)val)?.Dispose();
		}
	}
}
